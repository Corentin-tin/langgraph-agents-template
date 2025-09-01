"""Context configuration for the Retrieval Agent."""

from __future__ import annotations

import os
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Annotated, Any, Dict, Literal

from stromy.utils.prompt_loader import load_all_prompts_from_subfolders, Prompt


@dataclass(kw_only=True)
class RetrievalAgentContext:
    """The context for the Retrieval Agent."""

    prompt_folder_path: str = field(
        default="",
        metadata={
            "description": "Path to the folder containing prompt subfolders. "
            "If empty, uses the default prompts folder."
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

    response_model: Annotated[str, {"__template_metadata__": {"kind": "llm"}}] = field(
        default="openai:gpt-4.1",
        metadata={
            "description": "The language model used for generating responses. "
            "Should be in the form: provider:model-name."
        },
    )

    query_model: Annotated[str, {"__template_metadata__": {"kind": "llm"}}] = field(
        default="openai:gpt-4.1",
        metadata={
            "description": "The language model used for processing and refining queries. "
            "Should be in the form: provider:model-name."
        },
    )

    user_id: str = field(
        default="",
        metadata={
            "description": "Unique identifier for the user. Required for retrieval filtering."
        }
    )

    embedding_model: Annotated[
        str,
        {"__template_metadata__": {"kind": "embeddings"}},
    ] = field(
        default="openai/text-embedding-3-small",
        metadata={
            "description": "Name of the embedding model to use. Must be a valid embedding model name."
        },
    )

    retriever_provider: Annotated[
        Literal["elastic", "elastic-local", "pinecone", "mongodb"],
        {"__template_metadata__": {"kind": "retriever"}},
    ] = field(
        default="elastic",
        metadata={
            "description": "The vector store provider to use for retrieval. "
            "Options are 'elastic', 'elastic-local', 'pinecone', or 'mongodb'."
        },
    )

    search_kwargs: Dict[str, Any] = field(
        default_factory=dict,
        metadata={
            "description": "Additional keyword arguments to pass to the search function of the retriever."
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
            
        # Load prompts from specified folder
        try:
            self.prompts = await load_all_prompts_from_subfolders(self.prompt_folder_path)
        except Exception as e:
            raise RuntimeError(f"Failed to load prompts from '{self.prompt_folder_path}': {e}")
        
        # Validate main_prompt exists
        if "main_prompt" not in self.prompts:
            raise RuntimeError(f"No 'main_prompt' found in prompts folder '{self.prompt_folder_path}'")
        
        self._prompts_loaded = True