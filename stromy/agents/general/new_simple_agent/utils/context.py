"""Context configuration for the New Simple Agent."""

from __future__ import annotations

import os
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Annotated, Dict

from stromy.utils.prompt_loader import load_all_prompts_from_subfolders, Prompt


@dataclass(kw_only=True)
class NewSimpleAgentContext:
    """The context for the New Simple Agent."""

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
        default="openai:gpt-4.1",
        metadata={
            "description": "The language model to use. Format: provider:model-name."
        },
    )

    # Agent-specific configuration fields
    my_configurable_param: str = field(
        default="example",
        metadata={
            "description": "A configurable parameter for the agent."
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
        
        # Strict requirement - no fallbacks
        if "main_prompt" not in self.prompts:
            raise RuntimeError(
                f"Required prompt 'main_prompt' not found in '{self.prompt_folder_path}'. "
                f"Create prompts/main_prompt/ with system.txt and other required files."
            )
        self._prompts_loaded = True