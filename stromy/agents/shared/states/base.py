"""
Base state classes for Stromy agents.

This module provides base state classes that can be inherited by agent-specific states.
"""

from typing import List, Tuple, Dict, Any, TypedDict, Annotated
from operator import add
from pydantic import BaseModel

from stromy.utils.prompt_loader import Prompt


class BaseAgentState(TypedDict):
    """Base state class with common fields used across agents."""
    filenames: Annotated[List[str], add]
    prompts: Dict[str, Prompt]
    errors: Annotated[List[Tuple[str, str]], add]


class ExtractionMixin(TypedDict):
    """Mixin for agents that perform extraction operations."""
    results: Annotated[List[BaseModel], add]
    extracts: Annotated[Dict[str, Dict[str, Any]], add]


class DatabaseMixin(TypedDict):
    """Mixin for agents that perform database operations."""
    database_extracts: Dict[str, Any]


class StandardAgentState(BaseAgentState, ExtractionMixin, DatabaseMixin):
    """Standard state class combining all common mixins."""
    pass