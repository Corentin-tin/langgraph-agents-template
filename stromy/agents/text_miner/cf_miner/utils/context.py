"""Context configuration for the CF Miner Agent."""

from __future__ import annotations

import os
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Annotated, Dict, List, Optional

from stromy.utils.prompt_loader import load_all_prompts_from_subfolders, Prompt


@dataclass(kw_only=True)
class CFMinerContext:
    """The context for the CF Miner Agent."""

    prompt_folder_path: str = field(
        default="",
        metadata={
            "description": "Path to the folder containing prompt subfolders. "
            "If empty, uses the default prompts folder."
        },
    )

    prompts: Dict[str, Prompt] = field(
        default_factory=dict,
        metadata={"description": "All loaded prompts from subfolders."},
    )
    
    _prompts_loaded: bool = field(
        default=False,
        metadata={"description": "Flag to track if prompts have been loaded."},
    )

    model: Annotated[str, {"__template_metadata__": {"kind": "llm"}}] = field(
        default="openai:gpt-4o-mini",
        metadata={
            "description": "The language model to use. Format: provider:model-name."
        },
    )

    # CF Miner specific configuration fields
    folder_path: str = field(
        default="",
        metadata={
            "description": "Path to folder containing files to process"
        },
    )
    
    recursive: bool = field(
        default=False,
        metadata={
            "description": "Whether to include files in subfolders"
        },
    )
    
    file_extensions: Optional[List[str]] = field(
        default=None,
        metadata={
            "description": "List of file extensions to include (e.g., ['txt', 'md'])"
        },
    )
    
    model_temperature: float = field(
        default=0,
        metadata={
            "description": "Temperature for the LLM (0-1)"
        },
    )
    
    max_workers: int = field(
        default=1,
        metadata={
            "description": "Number of parallel workers for API calls (default: 1 for sequential)"
        },
    )
    
    output_folder: Optional[str] = field(
        default=None,
        metadata={
            "description": "Path where CSV files will be saved (default: None)"
        },
    )
    
    key_name: str = field(
        default="extracts",
        metadata={
            "description": "Name of the state key containing extracts (default: 'extracts')"
        },
    )
    
    enable_normalization: bool = field(
        default=True,
        metadata={
            "description": "Whether to create normalized tables with foreign keys (default: True)"
        },
    )
    
    visualize: bool = field(
        default=False,
        metadata={
            "description": "Whether to generate schema visualization for the extracted database (default: False)"
        },
    )
    
    def __post_init__(self) -> None:
        """Initialize context with environment variables."""
        for f in fields(self):
            if not f.init:
                continue
            if getattr(self, f.name) == f.default:
                setattr(self, f.name, os.environ.get(f.name.upper(), f.default))
        
        # Set default prompt folder path
        if not self.prompt_folder_path:
            current_dir = Path(__file__).parent
            self.prompt_folder_path = str(current_dir / "prompts")

    async def ensure_prompts_loaded(self) -> None:
        """Ensure prompts are loaded asynchronously."""
        if self._prompts_loaded:
            return
            
        try:
            self.prompts = await load_all_prompts_from_subfolders(
                self.prompt_folder_path
            )
        except Exception as e:
            raise RuntimeError(
                f"Failed to load prompts from '{self.prompt_folder_path}': {e}. "
                f"Ensure the prompts folder exists and contains required prompt files."
            )
        
        # Strict requirement - no fallbacks for required prompts
        required_prompts = ["extract_from_documents"]
        for required_prompt in required_prompts:
            if required_prompt not in self.prompts:
                raise RuntimeError(
                    f"Required prompt '{required_prompt}' not found in '{self.prompt_folder_path}'. "
                    f"Create prompts/{required_prompt}/ with system.txt and other required files."
                )
        self._prompts_loaded = True