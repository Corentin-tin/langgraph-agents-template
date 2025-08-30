"""
LangGraph agent for context free extraction with parallel processing.

This module defines a LangGraph StateGraph that iterates through files in a specified 
folder and extracts information following a structured specification. The agent uses
proper LangGraph typing and follows the framework's best practices for state management
and node function signatures.
"""

import logging
from typing import Any, Dict, List, Optional

from langgraph.graph import StateGraph, END
from langgraph.graph.state import CompiledStateGraph
from langchain_core.runnables import RunnableConfig

from .utils.state import (
    CFMinerState as State,
    CFMinerConfiguration as Configuration,
)
from .utils.nodes import (
    initialize_files_list,
    initialize_prompt_template,
    extract_from_documents,
    extract_to_database,
)

# Initialize logger
logger = logging.getLogger(__name__)

# Define the CF Miner graph with proper LangGraph typing
cf_miner: CompiledStateGraph = (
    StateGraph(State, config_schema=Configuration)
    .add_node("initialize_files_list", initialize_files_list)
    .add_node("initialize_prompt_template", initialize_prompt_template)
    .add_node("extract_from_documents", extract_from_documents)
    .add_node("extract_to_database", extract_to_database)
    .add_edge("__start__", "initialize_files_list")
    .add_edge("initialize_files_list", "initialize_prompt_template")
    .add_edge("initialize_prompt_template", "extract_from_documents")
    .add_edge("extract_from_documents", "extract_to_database")
    .add_edge("extract_to_database", END)
    .compile(name="CF Miner Agent")
)


def invoke_graph(
    folder_path: str, 
    prompt_folder: str,
    recursive: bool = False,
    file_extensions: Optional[List[str]] = None,
    model: str = "gpt-4.1-nano",
    model_temperature: float = 0,
    max_workers: int = 1,
    output_folder: Optional[str] = None,
    key_name: str = "extracts",
    enable_normalization: bool = True,
    visualize: bool = False,
) -> Dict[str, Any]:
    """
    Invoke the CF Miner graph with specified parameters using proper LangGraph configuration.
    
    This function provides a convenient interface to execute the CF Miner agent with
    type-safe configuration parameters that match the CFMinerConfiguration schema.
    
    Args:
        folder_path: Path to folder containing files to process
        prompt_folder: Path to folder containing prompt templates
        recursive: Whether to include files in subfolders
        file_extensions: List of file extensions to include (e.g., ["txt", "md"])
        model: Model to use for processing (default: "gpt-4o-mini")
        model_temperature: Temperature for the LLM (0-1)
        max_workers: Number of parallel workers for API calls (default: 1 for sequential)
        output_folder: Path where CSV files will be saved (default: None)
        key_name: Name of the state key containing extracts (default: "extracts")
        enable_normalization: Whether to create normalized tables with foreign keys (default: True)
        visualize: Whether to generate schema visualization for the extracted database (default: False)
        
    Returns:
        Dictionary containing processing results from the agent execution
        
    Raises:
        Exception: If the graph execution fails due to configuration or processing errors
    """
    # Build LangGraph configuration following the RunnableConfig pattern
    config: RunnableConfig = {
        "configurable": {
            "folder_path": folder_path,
            "recursive": recursive,
            "file_extensions": file_extensions,
            "model": model,
            "model_temperature": model_temperature,
            "prompt_folder": prompt_folder,
            "max_workers": max_workers,
            "output_folder": output_folder,
            "key_name": key_name,
            "enable_normalization": enable_normalization,
            "visualize": visualize
        }
    }
    
    # Initialize empty state (state will be populated by nodes)
    initial_state: State = {}
    
    try:
        logger.info(f"Invoking CF Miner agent with folder: {folder_path}, prompts: {prompt_folder}")
        result = cf_miner.invoke(initial_state, config)
        logger.info("CF Miner agent execution completed successfully")
        return result
    except Exception as e:
        logger.error(f"CF Miner agent execution failed: {str(e)}")
        raise
