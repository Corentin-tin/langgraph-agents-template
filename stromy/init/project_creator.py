import logging
import shutil
from pathlib import Path
from .config import ProjectConfig

# Initialize logger
logger = logging.getLogger(__name__)

TEMPLATES_DIR = Path(__file__).parent / 'templates'

def create_project_structure(config: ProjectConfig) -> None:
    """
    Create a structured project folder tree with prompts and templates.
    
    This function creates a standardized project structure for LangGraph-based
    AI applications with input/output folders, prompts, and configuration files.
    
    Create a folder tree with the structure:
        project_name/
            input_raw/
            input_loaded/
            intermediate_output/
            db/
            output/
            prompts/
                prompt_1/
                    system.txt
                    human.txt
                    response_format.py
                prompt_2/
                    system.txt
                    human.txt
                    response_format.py
                ...
            config.yaml
    Args:
        config (ProjectConfig): Configuration object containing project settings.
    
    Raises:
        ValueError: If configuration is invalid.
        OSError: If folder creation fails due to permissions or disk space.
    """
    # Validate configuration
    config.validate_base_folder()
    
    base_path = Path(config.base_folder)
    
    root_path = config.root_path
    
    # Get directories and files from config
    all_directories = config.get_all_directories()
    template_files = config.get_template_files()

    try:
        # Create root directory
        root_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created root folder: {root_path}")
        
        # Create subdirectories
        for directory in all_directories:
            dir_path = root_path / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.debug(f"Created directory: {dir_path}")
        
        # Copy template folders for prompts
        _copy_prompt_templates(config, root_path)
        
        # Create files from templates
        for rel_path, template_path in template_files:
            file_path = root_path / rel_path
            if not file_path.exists():
                try:
                    if not template_path.exists():
                        logger.warning(f"Template file not found: {template_path}")
                        continue
                    
                    content = template_path.read_text(encoding='utf-8')
                    file_path.write_text(content, encoding='utf-8')
                    logger.debug(f"Created file from template: {file_path}")
                except Exception as e:
                    logger.error(f"Error reading/writing {rel_path} template: {e}")
                    raise
            else:
                logger.debug(f"File already exists: {file_path}")
    except Exception as e:
        logger.error(f"Error creating folder tree: {e}")
        raise


def _copy_prompt_templates(config: ProjectConfig, root_path: Path) -> None:
    """Copy prompt template folders based on config.prompts list."""
    templates_prompts_dir = TEMPLATES_DIR / 'prompts'
    default_template = templates_prompts_dir / '1_prompt'
    
    for prompt_name in config.prompts:
        prompt_dest = root_path / 'prompts' / prompt_name
        
        # Check if specific template exists for this prompt name
        specific_template = templates_prompts_dir / prompt_name
        
        if specific_template.exists() and specific_template.is_dir():
            # Copy specific template
            if prompt_dest.exists():
                if prompt_dest.is_dir():
                    shutil.rmtree(prompt_dest)
                else:
                    prompt_dest.unlink()
            shutil.copytree(specific_template, prompt_dest)
            logger.debug(f"Copied specific template {specific_template} to {prompt_dest}")
        elif default_template.exists() and default_template.is_dir():
            # Copy default template
            if prompt_dest.exists():
                if prompt_dest.is_dir():
                    shutil.rmtree(prompt_dest)
                else:
                    prompt_dest.unlink()
            shutil.copytree(default_template, prompt_dest)
            logger.debug(f"Copied default template {default_template} to {prompt_dest}")
        else:
            logger.warning(f"No template found for prompt {prompt_name}, skipping")


def main() -> None:
    """Main function for testing the project structure creation."""
    config = ProjectConfig(
        project_name="iterator_test",
        base_folder=".",
        prompts=["prompt_1", "prompt_2", "prompt_3"],
        config="config"  # Use default config template
    )
    create_project_structure(config)


if __name__ == "__main__":
    main()