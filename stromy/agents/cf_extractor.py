"""LangGraph agent for context free extraction.

Iterates through files in a specified folder and extracts information
following a structured specification.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Tuple, TypedDict, Optional
import os
import logging

from langgraph.graph import StateGraph, END
from pydantic import BaseModel
from langchain.prompts.chat import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)

from stromy.utils.files_processing import (
    list_files,
    get_prompt_paths,
    extract_keys_from_prompt_template
)

# Initialize logger
logger = logging.getLogger(__name__)


class Configuration(TypedDict):
    """Configurable parameters for the context free extractor agent."""
    folder_path: str
    recursive: bool
    file_extensions: Optional[List[str]]
    model: str
    model_temperature: float
    prompt_template_folder: str
    response_format: BaseModel

@dataclass
class State:
    """Input state for the agent."""
    filenames: List[str] = field(default_factory=list)
    results: List[BaseModel] = field(default_factory=list)
    errors: List[Tuple[str, str]] = field(default_factory=list)


def initialize_files_list(state: State, config: Dict[str, Any]) -> Dict[str, Any]:
    """Initialize the list of files to process based on configuration."""
    configuration = config.get("configurable", {})
    folder_path = configuration.get("folder_path", "./")
    recursive = configuration.get("recursive", False)
    file_extensions = configuration.get("file_extensions")
    
    return {"filenames": list_files(folder_path, recursive, file_extensions)}


def initialize_prompt(state: State, config: Dict[str, Any]) -> Dict[str, Any]:
    """Initialize the prompt from the prompt template folder."""
    configuration = config.get("configurable", {})
    prompt_template_folder = configuration.get("prompt_template_folder", "")
    
    sys_path, human_path = get_prompt_paths(prompt_template_folder)

    syst_keys, human_keys = extract_keys_from_prompt_template(
        system_prompt_path=sys_path,
        human_prompt_path=human_path,
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            SystemMessagePromptTemplate.from_template_file(
                template_file=sys_path,
                input_variables=syst_keys,
            ),
            HumanMessagePromptTemplate.from_template_file(
                template_file=human_path,
                input_variables=human_keys,
            ),
        ]
    )
    logger.info("Prompt template:")
    prompt.pretty_print()


    
    return {"prompt_paths": prompt_paths}


def extract_from_document(state: State, config: Dict[str, Any]) -> Dict[str, Any]:
    """Process a single document from the file list."""
    if not state.filenames:
        return {}
    filename = state.filenames.pop(0)
    
    try:
        with open(filename, "r", encoding="utf-8") as f:
            text = f.read()
            
        # Simple processing (in real implementation this would use an LLM)
        result = f"Processed {filename}: {len(text)} characters"
        
        # Update results
        return {
            "results": state.results + [(filename, result)]
        }
    except Exception as e:
        return {
            "errors": state.errors + [(filename, str(e))]
        }


def should_continue(state: State) -> str:
    """Determine if processing should continue or end."""
    if state.filenames:
        return "process"
    return END


# Define the graph - this is what LangGraph looks for in the file
graph = (
    StateGraph(State, config_schema=Configuration)
    .add_node("initialize", initialize_files)
    .add_node("process", process_document)
    .add_edge("__start__", "initialize")
    .add_edge("initialize", "process")
    .add_conditional_edges("process", should_continue)
    .compile(name="Document Processing Agent")
)


def invoke_graph(
    folder_path: str, 
    recursive: bool = False,
    file_extensions: Optional[List[str]] = None,
    model_temperature: float = 0,
    prompt_template: str = "Extract summary from the following document:\n\n{doc_text}"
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
            "model_temperature": model_temperature,
            "prompt_template": prompt_template
        }
    }
    
    return graph.invoke({}, config)
