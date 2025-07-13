from typing import List, Tuple, Optional, TypedDict, Dict, Any
from langchain_core.prompts.chat import (
    ChatPromptTemplate,
)
from dataclasses import dataclass, field
from pydantic import BaseModel

from stromy.utils.prompt_loader import Prompt

class CFMinerConfiguration(TypedDict):
    """Configurable parameters for the context free extractor agent."""
    # The folder path (to the files to be processed)
    folder_path: str
    recursive: bool
    file_extensions: Optional[List[str]]
    # Prompt and response_format template
    prompt_folder: str
    # The model
    model: str
    model_temperature: float
    # Database extraction parameters
    output_folder_path: Optional[str]
    key_name: Optional[str]
    enable_normalization: Optional[bool]

@dataclass
class CFMinerState:
    """Input state for the agent."""
    filenames: List[str] = field(default_factory=list)
    prompts: Dict[str, Prompt] = field(default_factory=dict)
    results: List[BaseModel] = field(default_factory=list)
    errors: List[Tuple[str, str]] = field(default_factory=list)
    extracts: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    database_extracts: Dict[str, Any] = field(default_factory=dict)