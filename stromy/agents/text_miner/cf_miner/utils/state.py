from typing import List, Tuple, Optional, TypedDict
from langchain_core.prompts.chat import (
    ChatPromptTemplate,
)
from dataclasses import dataclass, field
from pydantic import BaseModel

class CFMinerConfiguration(TypedDict):
    """Configurable parameters for the context free extractor agent."""
    folder_path: str
    recursive: bool
    file_extensions: Optional[List[str]]
    model: str
    model_temperature: float
    prompt_template_folder: str
    response_format: BaseModel

@dataclass
class CFMinerState:
    """Input state for the agent."""
    filenames: List[str] = field(default_factory=list)
    prompt_template: Optional[ChatPromptTemplate] = None
    results: List[BaseModel] = field(default_factory=list)
    errors: List[Tuple[str, str]] = field(default_factory=list)