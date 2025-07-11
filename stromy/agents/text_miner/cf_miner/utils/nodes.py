from typing import Dict, Any
from .state import CFMinerState
from stromy.utils.file_operations import list_files_by_extension


def initialize_files_list(state: CFMinerState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Initialize the list of files to process based on configuration."""
    configuration = config.get("configurable", {})
    folder_path = configuration.get("folder_path", "./")
    recursive = configuration.get("recursive", False)
    file_extensions = configuration.get("file_extensions")
    
    return {"filenames": list_files_by_extension(folder_path, recursive, file_extensions)}