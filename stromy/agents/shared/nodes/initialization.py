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
    
    try:
        filenames = list_files_by_extension(folder_path, file_extensions, recursive)
        logger.info(f"Successfully found {len(filenames)} files in {folder_path} (recursive={recursive})")
        return {"filenames": filenames}
    except Exception as e:
        logger.error(f"Failed to list files in {folder_path}: {str(e)}")
        return {"errors": [("file_listing", f"Failed to list files: {str(e)}")]}


def initialize_prompt_template(state: Any, config: Dict[str, Any]) -> Dict[str, Any]:
    """Initialize prompts by loading them from the specified folder."""
    configuration = config.get("configurable", {})
    prompt_folder = configuration.get("prompt_folder")
    
    if not prompt_folder:
        logger.error("No prompt_folder specified in configuration")
        return {"errors": [("configuration", "prompt_folder not specified")]}
    
    try:
        prompts = load_prompts_from_folder(prompt_folder)
        logger.info(f"Successfully loaded {len(prompts)} prompts from {prompt_folder}")
        return {"prompts": prompts}
    except Exception as e:
        logger.error(f"Failed to load prompts from {prompt_folder}: {str(e)}")
        return {"errors": [("prompt_loading", f"Failed to load prompts: {str(e)}")]}