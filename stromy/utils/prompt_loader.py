import logging
import importlib.util
from pathlib import Path
from typing import List, Optional, Any, Dict
from pydantic import BaseModel
from langchain_core.prompts.chat import ChatPromptTemplate

logger = logging.getLogger(__name__)


class Prompt(BaseModel):
    """Individual prompt with template, keys, and response format."""
    prompt_template: ChatPromptTemplate
    keys: List[str]
    response_format: Any  # BaseModel class, not instance
    prompt_variables: Dict[str, Any] = {}  # Template variables from settings.yaml

    class Config:
        arbitrary_types_allowed = True


def _load_response_format_from_file(response_format_path: Path) -> Optional[BaseModel]:
    """
    Dynamically import and extract BaseModel from response_format.py file.
    
    Args:
        response_format_path: Path to the response_format.py file
        
    Returns:
        BaseModel class or None if not found/invalid
    """
    if not response_format_path.exists():
        logger.warning(f"Response format file not found: {response_format_path}")
        return None
    
    try:
        spec = importlib.util.spec_from_file_location("response_format", response_format_path)
        if spec is None or spec.loader is None:
            logger.error(f"Could not load spec for {response_format_path}")
            return None
            
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Find all BaseModel subclasses in the module and return the last one
        base_models = []
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (isinstance(attr, type) and 
                issubclass(attr, BaseModel) and 
                attr != BaseModel):
                base_models.append((attr_name, attr))
        
        if base_models:
            # Return the last BaseModel found (typically the main schema)
            last_name, last_class = base_models[-1]
            logger.info(f"Found {len(base_models)} BaseModel classes, using last one: {last_name}")
            return last_class
                
        logger.warning(f"No BaseModel subclass found in {response_format_path}")
        return None
        
    except Exception as e:
        logger.error(f"Error loading response format from {response_format_path}: {str(e)}")
        return None


def _load_template_variables_from_settings(settings_config: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Load template variables from settings.yaml configuration.
    
    Args:
        settings_config: Settings configuration containing template_variables
        
    Returns:
        Dictionary of template variables or empty dict if not found
    """
    if not settings_config:
        logger.debug("No settings configuration provided")
        return {}
    
    if 'prompts' not in settings_config:
        logger.debug("No prompts section found in settings configuration")
        return {}
    
    template_variables = settings_config['prompts'].get('template_variables', {})
    if template_variables:
        logger.info(f"Loaded {len(template_variables)} template variables from settings.yaml")
        logger.debug(f"Template variables: {list(template_variables.keys())}")
    else:
        logger.debug("No template_variables found in settings.yaml")
    
    return template_variables


def _create_prompt_from_folder(prompt_folder_path: Path, prompt_variables: Dict[str, Any] = None) -> Optional[Prompt]:
    """
    Create a Prompt object from a single prompt folder.
    
    Args:
        prompt_folder_path: Path to folder containing system.txt, human.txt, response_format.py
        prompt_variables: Dictionary of template variables from settings.yaml
        
    Returns:
        Prompt object or None if creation fails
    """
    system_path = prompt_folder_path / "system.txt"
    human_path = prompt_folder_path / "human.txt"
    response_format_path = prompt_folder_path / "response_format.py"
    
    # Check required files exist
    if not system_path.exists():
        logger.error(f"System prompt file not found: {system_path}")
        return None
        
    if not human_path.exists():
        logger.error(f"Human prompt file not found: {human_path}")
        return None
    
    try:
        # Read template files and create prompt template
        with open(system_path, 'r', encoding='utf-8') as f:
            system_content = f.read()
        
        with open(human_path, 'r', encoding='utf-8') as f:
            human_content = f.read()
        
        # Create ChatPromptTemplate from the content
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", system_content),
            ("human", human_content)
        ])
        
        # Extract template variables
        keys = prompt_template.input_variables
        logger.info(f"Extracted {len(keys)} template variables: {keys}")
        
        # Load response format
        response_format = _load_response_format_from_file(response_format_path)
        if response_format is None:
            logger.warning(f"No response format found for {prompt_folder_path.name}, using default BaseModel")
            response_format = BaseModel
        
        return Prompt(
            prompt_template=prompt_template,
            keys=keys,
            response_format=response_format,
            prompt_variables=prompt_variables or {}
        )
        
    except Exception as e:
        logger.error(f"Error creating prompt from {prompt_folder_path}: {str(e)}")
        return None


def load_prompts_from_folder(folder_path: str, settings_config: Dict[str, Any] = None) -> Dict[str, Prompt]:
    """
    Load prompts from a folder structure containing prompt subdirectories.
    
    Expected structure:
    folder_path/
    ├── a_prompt/
    │   ├── human.txt
    │   ├── system.txt
    │   └── response_format.py
    ├── b_prompt/
    │   ├── human.txt
    │   ├── system.txt
    │   └── response_format.py
    
    Args:
        folder_path: Path to folder containing prompt subdirectories
        settings_config: Optional settings configuration containing template_variables
        
    Returns:
        Dictionary mapping prompt folder names to Prompt objects
        
    Raises:
        ValueError: If folder_path is invalid or doesn't exist
    """
    if not folder_path:
        raise ValueError("folder_path cannot be empty")
    
    base_path = Path(folder_path)
    if not base_path.exists():
        raise ValueError(f"Folder path does not exist: {folder_path}")
    
    if not base_path.is_dir():
        raise ValueError(f"Path is not a directory: {folder_path}")
    
    logger.info(f"Loading prompts from folder: {folder_path}")
    
    # Load template variables from settings.yaml
    prompt_variables = _load_template_variables_from_settings(settings_config)
    
    prompts = {}
    
    # Find all subdirectories that could contain prompts
    prompt_folders = [d for d in base_path.iterdir() if d.is_dir()]
    
    # Sort to ensure consistent ordering (a_prompt, b_prompt, etc.)
    prompt_folders.sort()
    
    for prompt_folder in prompt_folders:
        logger.info(f"Processing prompt folder: {prompt_folder.name}")
        
        prompt = _create_prompt_from_folder(prompt_folder, prompt_variables)
        if prompt is not None:
            prompts[prompt_folder.name] = prompt
            logger.info(f"Successfully loaded prompt from: {prompt_folder.name}")
        else:
            logger.warning(f"Failed to load prompt from: {prompt_folder.name}")
    
    logger.info(f"Loaded {len(prompts)} prompts total")
    
    return prompts