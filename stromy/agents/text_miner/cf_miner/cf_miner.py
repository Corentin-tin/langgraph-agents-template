"""LangGraph agent for context free extraction.

Iterates through files in a specified folder and extracts information
following a structured specification.
"""

import logging

from typing import Any, Dict, List, Optional
from pydantic import BaseModel
from langgraph.graph import StateGraph, END

from .utils.state import (
    CFMinerState as State,
    CFMinerConfiguration as Configuration,
)
from .utils.nodes import (
    initialize_files_list,
)


# Initialize logger
logger = logging.getLogger(__name__)

cf_miner = (
    StateGraph(State, config_schema=Configuration)
    .add_node("initialize_files_list", initialize_files_list)
    .add_edge("__start__", "initialize_files_list")
    .add_edge("initialize_files_list", END)
    .compile(name="Document Processing Agent")
)


def invoke_graph(
    folder_path: str, 
    prompt_template_folder: str,
    response_format: BaseModel,
    recursive: bool = False,
    file_extensions: Optional[List[str]] = None,
    model: str = "gpt-4.1-nano",
    model_temperature: float = 0,
) -> Dict[str, Any]:
    """
    Function to invoke the graph with specified parameters.
    
    Args:
        folder_path: Path to folder containing files to process
        recursive: Whether to include files in subfolders
        file_extensions: List of file extensions to include (e.g., ["txt", "md"])
        model_temperature: Temperature for the LLM (0-1)
        prompt_template: Template string with {doc_text} placeholder
        
    Returns:
        Dictionary containing processing results
    """
    config = {
        "configurable": {
            "folder_path": folder_path,
            "recursive": recursive,
            "file_extensions": file_extensions,
            "model": model,
            "model_temperature": model_temperature,
            "prompt_template_folder": prompt_template_folder,
            "response_format": response_format
        }
    }
    
    return cf_miner.invoke({}, config)
