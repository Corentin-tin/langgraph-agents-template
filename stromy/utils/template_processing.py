import logging
import re
from pathlib import Path
from typing import List, Tuple

# Initialize logger
logger = logging.getLogger(__name__)


def get_template_paths(
    prompt_folder: str, 
    subfolder: str = "content"
) -> Tuple[str, str]:
    """
    Returns the paths to the system and human prompt templates.

    Args:
        prompt_folder (str): Path to the folder containing prompt templates.
        subfolder (str): Subfolder name where the templates are stored.

    Returns:
        Tuple[str, str]: Paths to the system and human prompt templates.
    
    Raises:
        ValueError: If prompt_folder is invalid or doesn't exist.
    """
    if not prompt_folder:
        raise ValueError("prompt_folder cannot be empty")
    
    prompt_path = Path(prompt_folder)
    if not prompt_path.exists():
        raise ValueError(f"Prompt folder does not exist: {prompt_folder}")
    
    content_folder = prompt_path / subfolder
    system_path = content_folder / "system.txt"
    human_path = content_folder / "human.txt"
    
    return str(system_path), str(human_path)


def _extract_template_keys(template_content: str) -> List[str]:
    """
    Extract template variable keys from template content.
    
    Args:
        template_content (str): The template content to parse.
        
    Returns:
        List[str]: List of unique template variable keys.
    """
    if not template_content:
        return []
    
    # Extract keys using regex and clean them
    keys = re.findall(r'\{([^}]+)\}', template_content)
    cleaned_keys = [key.strip() for key in keys if key.strip()]
    
    # Remove duplicates while preserving order
    seen = set()
    unique_keys = []
    for key in cleaned_keys:
        if key not in seen:
            seen.add(key)
            unique_keys.append(key)
    
    return unique_keys


def extract_template_variables(
    system_prompt_path: str, 
    human_prompt_path: str
) -> Tuple[List[str], List[str]]:
    """
    Extracts template variables from prompt template files.

    Args:
        system_prompt_path (str): Path to the system prompt template file.
        human_prompt_path (str): Path to the human prompt template file.

    Returns:
        Tuple[List[str], List[str]]: A tuple containing:
            - system_keys (List[str]): List of keys extracted from the system prompt.
            - human_keys (List[str]): List of keys extracted from the human prompt.
    """
    system_keys = []
    system_path = Path(system_prompt_path)
    
    if system_path.exists():
        try:
            with system_path.open('r', encoding='utf-8') as f:
                system_content = f.read()
                system_keys = _extract_template_keys(system_content)
                logger.info(f"Extracted {len(system_keys)} keys from system prompt: {system_keys}")
        except Exception as e:
            logger.error(f"Error reading system prompt file {system_prompt_path}: {str(e)}")
    else:
        logger.warning(f"System prompt file not found: {system_prompt_path}")

    human_keys = []
    human_path = Path(human_prompt_path)
    
    if human_path.exists():
        try:
            with human_path.open('r', encoding='utf-8') as f:
                human_content = f.read()
                human_keys = _extract_template_keys(human_content)
                logger.info(f"Extracted {len(human_keys)} keys from human prompt: {human_keys}")
        except Exception as e:
            logger.error(f"Error reading human prompt file {human_prompt_path}: {str(e)}")
    else:
        logger.warning(f"Human prompt file not found: {human_prompt_path}")
    
    return system_keys, human_keys


def validate_template_variables(
    template_content: str, 
    required_variables: List[str]
) -> Tuple[bool, List[str]]:
    """
    Validate that a template contains all required variables.
    
    Args:
        template_content (str): The template content to validate.
        required_variables (List[str]): List of required variable names.
        
    Returns:
        Tuple[bool, List[str]]: A tuple containing:
            - is_valid (bool): True if all required variables are present.
            - missing_variables (List[str]): List of missing required variables.
    """
    template_keys = _extract_template_keys(template_content)
    template_keys_set = set(template_keys)
    required_set = set(required_variables)
    
    missing_variables = list(required_set - template_keys_set)
    is_valid = len(missing_variables) == 0
    
    return is_valid, missing_variables