import os
import logging
from typing import List, Optional
import urllib.parse

from langchain_core.documents import Document

# Initialize logger
logger = logging.getLogger(__name__)

def list_files(
        folder_path: str, 
        file_extensions: Optional[List[str]], 
        recursive: bool = False
    ) -> List[str]:
    """
    List all files in a given folder.

    Args:
        folder_path: Path to the folder.
        recursive: Whether to include files in subfolders.
        file_extensions: List of file extensions to filter by (e.g., ['txt', 'md']).

    Returns:
        List of file paths.
    """
    logger.debug(f"Listing files in {folder_path} with recursive={recursive}")
    result = []
    
    try:
        if recursive:
            for root, _, files in os.walk(folder_path):
                for file in files:
                    result.append(os.path.join(root, file))
        else:
            with os.scandir(folder_path) as entries:
                for entry in entries:
                    if entry.is_file():
                        result.append(entry.path)
        
        all_files = result.copy()
        if file_extensions:
            filenames = [
                f for f in all_files 
                if any(f.lower().endswith(f".{ext.lower()}") for ext in file_extensions)
            ]
        else:
            filenames = all_files

        logger.debug(f"Found {len(filenames)} files")
        return filenames
    except Exception as e:
        logger.error(f"Error listing files in {folder_path}: {str(e)}")
        return []


def get_file_type(file_path: str) -> str:
    """
    Determine the type of file from its path or URL.

    Args:
        file_path (str): Path to the file.

    Returns:
        str: File type (extension or "url").
    """
    # Check if it's a URL
    parsed = urllib.parse.urlparse(file_path)
    if parsed.scheme and parsed.netloc:
        return "url"
    # Extract file extension
    _, ext = os.path.splitext(file_path)
    if ext:
        return ext.lower().lstrip('.')
    return "unknown"


def get_prompt_paths(prompt_folder: str, subfolder: str = "content") -> tuple[str, str]:
    """
    Returns the paths to the system and human prompt templates.

    Args:
        prompt_folder (str): Path to the folder containing prompt templates.
        subfolder (str): Subfolder name where the templates are stored.

    Returns:
        tuple[str, str]: Paths to the system and human prompt templates.
    """
    content_folder = os.path.join(prompt_folder, subfolder)
    sys_path = os.path.join(content_folder, "system.txt")
    human_path = os.path.join(content_folder, "human.txt")
    return sys_path, human_path


def extract_keys_from_prompt_template(system_prompt_path: str, human_prompt_path: str) -> tuple[list[str], list[str]]:
    """
    Extracts keys from prompt templates in a given folder.

    Args:
        system_prompt_path (str): Path to the system prompt template file.
        human_prompt_path (str): Path to the human prompt template file.

    Returns:
        tupe: A tuple containing:
            - syst_keys (list): List of keys extracted from the system prompt.
            - human_keys (list): List of keys extracted from the human prompt.
    """
    syst_keys = []
    if os.path.exists(system_prompt_path):
        with open(system_prompt_path, 'r') as f:
            system_prompt = f.read()
            # Extract keys from system prompt between { and }
            syst_keys += [key.strip() for key in system_prompt.split("{")[1:] if "}" in key]
            syst_keys = [key.split("}")[0].strip() for key in syst_keys]
            logger.info(f"Extracted keys from system prompt: {syst_keys}")
    else:
        logger.warning(f"System prompt file not found: {system_prompt_path}")

    human_keys = []
    if os.path.exists(human_prompt_path):
        with open(human_prompt_path, 'r') as f:
            human_prompt = f.read()
            # Extract keys from human prompt between { and }
            human_keys += [key.strip() for key in human_prompt.split("{")[1:] if "}" in key]
            human_keys = [key.split("}")[0].strip() for key in human_keys]
            logger.info(f"Extracted keys from human prompt: {human_keys}")
    else:
        logger.warning(f"Human prompt file not found: {human_prompt_path}")
    return syst_keys, human_keys

def load_document(
        content_path: str,
        metadata_path: Optional[str] = None
    ) -> Document:
    """
    Load document content and metadata into a Document object.

    Args:
        content_path (str): Path to the content file.
        metadata_path (Optional[str]): Path to the metadata file. If not provided,
                                    it will be derived from content_path.

    Returns:
        Document: A Document object containing the content and metadata.
    """
    try:
        # Read content
        with open(content_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # If metadata_path not provided, derive it from content_path
        if metadata_path is None:
            if content_path.endswith('.md'):
                # Replace 'md' with 'json' in the path
                metadata_path = content_path.replace('/md/', '/json/').replace('.md', '.json')
            else:
                # For other file types
                base_path, _ = os.path.splitext(content_path)
                metadata_path = f"{base_path}.json"
        
        metadata = {}
        # Load metadata if exists
        if os.path.exists(metadata_path):
            try:
                import json
                with open(metadata_path, 'r', encoding='utf-8') as meta_file:
                    metadata = json.load(meta_file)
                logger.debug(f"Loaded metadata from {metadata_path}")
            except Exception as e:
                logger.warning(f"Failed to load metadata from {metadata_path}: {str(e)}")
        else:
            logger.debug(f"No metadata found at {metadata_path}")
        
        # Create document with content and metadata
        return Document(page_content=content, metadata=metadata)
    
    except Exception as e:
        logger.error(f"Error loading document from {content_path}: {str(e)}")
        # Return empty document in case of error
        return Document(page_content="", metadata={})
