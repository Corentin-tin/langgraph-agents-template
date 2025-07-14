"""
Base state classes for Stromy agents.

This module provides base state classes that can be inherited by agent-specific states.
"""

from typing import List, Tuple, Dict, Any
from dataclasses import dataclass, field
from pydantic import BaseModel

from stromy.utils.prompt_loader import Prompt


@dataclass
class BaseAgentState:
    """Base state class with common fields used across agents."""
    filenames: List[str] = field(default_factory=list)
    prompts: Dict[str, Prompt] = field(default_factory=dict)
    errors: List[Tuple[str, str]] = field(default_factory=list)


@dataclass
class ExtractionMixin:
    """Mixin for agents that perform extraction operations."""
    results: List[BaseModel] = field(default_factory=list)
    extracts: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class DatabaseMixin:
    """Mixin for agents that perform database operations."""
    database_extracts: Dict[str, Any] = field(default_factory=dict)


@dataclass
class StandardAgentState(BaseAgentState, ExtractionMixin, DatabaseMixin):
    """Standard state class combining all common mixins."""
    pass