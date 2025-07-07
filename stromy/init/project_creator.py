import logging
from pathlib import Path

# Initialize logger
logger = logging.getLogger(__name__)

TEMPLATES_DIR = Path(__file__).parent / 'templates'

def create_project_structure(
    base_folder: str,
    tree_name: str,
    number_of_prompts: int = 1
) -> None:
    """
    Create a structured project folder tree with prompts and templates.
    
    This function creates a standardized project structure for LangGraph-based
    AI applications with input/output folders, prompts, and configuration files.
    
    Create a folder tree with the structure:
        tree_name/
            input_raw/
            input_loaded/
            intermediate_output/
            db/
            output/
            prompts/
                a_prompt/
                    content/
                        system.txt
                        human.txt
                    context/
                        system.txt
                        human.txt
                    Schema.py
                b_prompt/
                    content/
                        system.txt
                        human.txt
                    context/
                        system.txt
                        human.txt
                    Schema.py
                ...
            settings.yaml
    Args:
        base_folder (str): The base directory where the tree will be created.
        tree_name (str): The name of the root folder for the tree.
        number_of_prompts (int): The number of prompt folders to create (default: 1).
    
    Raises:
        ValueError: If base_folder doesn't exist or tree_name is invalid.
        OSError: If folder creation fails due to permissions or disk space.
    """
    # Input validation
    if not base_folder or not tree_name:
        raise ValueError("base_folder and tree_name cannot be empty")
    
    if number_of_prompts < 1:
        raise ValueError("number_of_prompts must be at least 1")
    
    base_path = Path(base_folder)
    if not base_path.exists():
        raise ValueError(f"Base folder does not exist: {base_folder}")
    
    if not base_path.is_dir():
        raise ValueError(f"Base path is not a directory: {base_folder}")
    
    root_path = base_path / tree_name
    subfolders = [
        'input_raw',
        'input_loaded',
        'output',
        'intermediate_output',
        'db',
    ]
    for i in range(number_of_prompts):
        prompt_letter = chr(97 + i)  # 97 is ASCII for 'a'
        subfolders.append(str(Path('prompts') / f'{prompt_letter}_prompt' / 'content'))
        subfolders.append(str(Path('prompts') / f'{prompt_letter}_prompt' / 'context'))

    files_to_create = [
        ('settings.yaml', TEMPLATES_DIR / 'settings.yaml')
    ]

    for i in range(number_of_prompts):
        prompt_letter = chr(97 + i)  # 97 is ASCII for 'a'
        template_letter = '1'  # We'll still use the '1_prompt' template for all alphabetic prompts
        
        template_base = TEMPLATES_DIR / 'prompts' / f'{template_letter}_prompt'
        prompt_base = Path('prompts') / f'{prompt_letter}_prompt'
        
        files_to_create.extend([
            (str(prompt_base / 'Schema.py'), template_base / 'Schema.py'),
            (str(prompt_base / 'content' / 'system.txt'), template_base / 'content' / 'system.txt'),
            (str(prompt_base / 'content' / 'human.txt'), template_base / 'content' / 'human.txt'),
            (str(prompt_base / 'context' / 'system.txt'), template_base / 'context' / 'system.txt'),
            (str(prompt_base / 'context' / 'human.txt'), template_base / 'context' / 'human.txt')
        ])

    try:
        # Create root directory
        root_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created root folder: {root_path}")
        
        # Create subdirectories
        for sub in subfolders:
            sub_path = root_path / sub
            sub_path.mkdir(parents=True, exist_ok=True)
            logger.debug(f"Created subfolder: {sub_path}")
        
        # Create files from templates
        for rel_path, template_path in files_to_create:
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

def main() -> None:
    """Main function for testing the project structure creation."""
    base_folder: str = "."
    tree_name: str = "iterator_test"
    create_project_structure(base_folder, tree_name)


if __name__ == "__main__":
    main()