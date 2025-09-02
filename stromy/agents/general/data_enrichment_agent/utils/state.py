"""State definitions for the Data Enrichment Agent."""

from __future__ import annotations
from typing import Annotated, Any, Dict, Optional
from langgraph.graph import MessagesState
from langgraph.managed import IsLastStep
import operator


class DataEnrichmentAgentState(MessagesState):
    """Complete state for the Data Enrichment Agent."""
    
    # Core LangGraph state
    is_last_step: IsLastStep
    
    # Data enrichment specific fields with defaults
    topic: str = ""
    """The topic for which the agent is tasked to gather information."""
    
    extraction_schema: Optional[Dict[str, Any]] = None
    """The json schema defines the information the agent is tasked with filling out."""
    
    info: Optional[Dict[str, Any]] = None
    """The info state tracks the current extracted data for the given topic, conforming to the provided schema."""
    
    loop_step: Annotated[int, operator.add] = 0
    """Counter for processing loops to manage iteration limits."""
    
    reflection_attempts: Annotated[int, operator.add] = 0
    """Counter for reflection attempts to prevent infinite reflection loops."""


__all__ = [
    "DataEnrichmentAgentState",
]