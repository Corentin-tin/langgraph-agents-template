"""
Common initialization node functions for Stromy agents.

This module contains shared node functions for initializing files and prompts.
"""

import logging
from typing import Dict, Any
from stromy.utils.file_operations import list_files_by_extension
from stromy.utils.prompt_loader import load_prompts_from_folder

logger = logging.getLogger(__name__)


def initialize_files_list(state: Any, config: Dict[str, Any]) -> Dict[str, Any]:
    """Initialize the list of files to process based on configuration."""
    configuration = config.get("configurable", {})
    folder_path = configuration.get("folder_path", "./")
    recursive = configuration.get("recursive", False)
    file_extensions = configuration.get("file_extensions")
    
    logger.info(f"Initializing file list from: {folder_path} (recursive={recursive}, extensions={file_extensions})")
    
    try:
        filenames = list_files_by_extension(folder_path, file_extensions, recursive)
        logger.info(f"File discovery completed: {len(filenames)} files found")
        logger.debug(f"Files found: {filenames[:5]}{'...' if len(filenames) > 5 else ''}")
        return {"filenames": filenames}
    except Exception as e:
        logger.error(f"File discovery failed in {folder_path}: {str(e)}")
        return {"errors": [("file_listing", f"Failed to list files: {str(e)}")]}


def initialize_prompt_template(state: Any, config: Dict[str, Any]) -> Dict[str, Any]:
    """Initialize prompts by loading them from the specified folder."""
    configuration = config.get("configurable", {})
    prompt_folder = configuration.get("prompt_folder")
    
    if not prompt_folder:
        logger.error("No prompt_folder specified in configuration")
        return {"errors": [("configuration", "prompt_folder not specified")]}
    
    logger.info(f"Loading prompts from: {prompt_folder}")
    
    # Get template variables from config
    template_variables = configuration.get("template_variables", {})
    
    # Create minimal settings config for the prompt loader
    settings_config = None
    if template_variables:
        settings_config = {
            "prompts": {
                "template_variables": template_variables
            }
        }
        logger.debug(f"Using template variables from config: {list(template_variables.keys())}")
    
    try:
        prompts = load_prompts_from_folder(prompt_folder, settings_config)
        prompt_names = list(prompts.keys())
        logger.info(f"Prompt loading completed: {len(prompts)} prompts loaded")
        logger.debug(f"Loaded prompts: {prompt_names}")
        return {"prompts": prompts}
    except Exception as e:
        logger.error(f"Prompt loading failed from {prompt_folder}: {str(e)}")
        return {"errors": [("prompt_loading", f"Failed to load prompts: {str(e)}")]}