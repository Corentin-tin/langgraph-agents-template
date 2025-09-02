"""Context configuration for the Memory Agent."""

from __future__ import annotations

import os
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Annotated, Dict

from stromy.utils.prompt_loader import load_all_prompts_from_subfolders, Prompt


@dataclass(kw_only=True)
class MemoryAgentContext:
    """The context for the Memory agent."""

    user_id: str = field(
        default="default",
        metadata={
            "description": "The ID of the user to remember in the conversation."
        },
    )

    prompt_folder_path: str = field(
        default="",
        metadata={
            "description": "Path to the folder containing prompt subfolders. "
            "If empty, uses the default prompts folder."
        },
    )

    system_prompt: str = field(
        default="",
        metadata={
            "description": "The system prompt to use for the agent's interactions. "
            "This prompt sets the context and behavior for the agent."
        },
    )

    prompts: Dict[str, Prompt] = field(
        default_factory=dict,
        metadata={
            "description": "All loaded prompts from subfolders."
        },
    )
    
    _prompts_loaded: bool = field(
        default=False,
        metadata={
            "description": "Flag to track if prompts have been loaded asynchronously."
        },
    )

    model: Annotated[str, {"__template_metadata__": {"kind": "llm"}}] = field(
        default="anthropic/claude-3-5-sonnet-20240620",
        metadata={
            "description": "The name of the language model to use for the agent's main interactions. "
            "Should be in the form: provider/model-name."
        },
    )

    def __post_init__(self) -> None:
        """Fetch env vars for attributes that were not passed as args."""
        for f in fields(self):
            if not f.init:
                continue

            if getattr(self, f.name) == f.default:
                setattr(self, f.name, os.environ.get(f.name.upper(), f.default))
        
        # Set default prompt folder path if not provided
        if not self.prompt_folder_path:
            current_dir = Path(__file__).parent
            self.prompt_folder_path = str(current_dir / "prompts")

    async def ensure_prompts_loaded(self) -> None:
        """Ensure prompts are loaded asynchronously."""
        if self._prompts_loaded:
            return
            
        # Load prompts from specified folder or default fallback folder
        try:
            self.prompts = await load_all_prompts_from_subfolders(self.prompt_folder_path)
        except Exception as e:
            # Try fallback folder if primary fails
            if self.prompt_folder_path != str(Path(__file__).parent / "prompts"):
                fallback_path = str(Path(__file__).parent / "prompts")
                try:
                    self.prompts = await load_all_prompts_from_subfolders(fallback_path)
                except Exception as fallback_error:
                    raise RuntimeError(f"Failed to load prompts from both '{self.prompt_folder_path}' and fallback '{fallback_path}': {e}, {fallback_error}")
            else:
                raise RuntimeError(f"Failed to load prompts from '{self.prompt_folder_path}': {e}")
        
        # Validate main_prompt exists
        if "main_prompt" not in self.prompts:
            raise RuntimeError(f"No 'main_prompt' found in prompts folder '{self.prompt_folder_path}'")
        self._prompts_loaded = True