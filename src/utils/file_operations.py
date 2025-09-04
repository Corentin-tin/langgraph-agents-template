import logging
import urllib.parse
from pathlib import Path
from typing import List, Optional

# Initialize logger
logger = logging.getLogger(__name__)


def list_files_by_extension(
    folder_path: str,
    file_extensions: Optional[List[str]] = None,
    recursive: bool = False
) -> List[str]:
    """
    List all files in a given folder, optionally filtered by extensions.

    Args:
        folder_path (str): Path to the folder.
        file_extensions (Optional[List[str]]): List of file extensions to filter by 
                                                (e.g., ['txt', 'md']). If None, all files are returned.
        recursive (bool): Whether to include files in subfolders.

    Returns:
        List[str]: List of file paths.
    
    Raises:
        ValueError: If folder_path is invalid or doesn't exist.
    """
    logger.debug(f"Listing files in {folder_path} with recursive={recursive}")
    
    # Input validation
    if not folder_path:
        raise ValueError("folder_path cannot be empty")
    
    folder = Path(folder_path)
    if not folder.exists():
        raise ValueError(f"Folder does not exist: {folder_path}")
    
    if not folder.is_dir():
        raise ValueError(f"Path is not a directory: {folder_path}")
    
    try:
        files = []
        if recursive:
            for file_path in folder.rglob('*'):
                if file_path.is_file():
                    files.append(str(file_path))
        else:
            for file_path in folder.iterdir():
                if file_path.is_file():
                    files.append(str(file_path))
        
        # Filter by extensions if provided
        if file_extensions:
            # Normalize extensions (remove dots, convert to lowercase)
            normalized_extensions = {ext.lower().lstrip('.') for ext in file_extensions}
            filtered_files = [
                f for f in files
                if Path(f).suffix.lower().lstrip('.') in normalized_extensions
            ]
            files = filtered_files

        logger.debug(f"Found {len(files)} files")
        return files
        
    except Exception as e:
        logger.error(f"Error listing files in {folder_path}: {str(e)}")
        raise


def get_file_type(file_path: str) -> str:
    """
    Determine the type of file from its path or URL.

    Args:
        file_path (str): Path to the file or URL.

    Returns:
        str: File type (extension without dot, "url", or "unknown").
    
    Examples:
        >>> get_file_type("document.pdf")
        'pdf'
        >>> get_file_type("https://example.com/page")
        'url'
        >>> get_file_type("file_without_extension")
        'unknown'
    """
    if not file_path:
        return "unknown"
    
    # Check if it's a URL
    parsed = urllib.parse.urlparse(file_path)
    if parsed.scheme and parsed.netloc:
        return "url"
    
    # Extract file extension
    path = Path(file_path)
    if path.suffix:
        return path.suffix.lower().lstrip('.')
    
    return "unknown"