"""State definitions for the New Simple Agent."""

from __future__ import annotations
from langgraph.graph import MessagesState
from langgraph.managed import IsLastStep


class NewSimpleAgentState(MessagesState):
    """Complete state for the New Simple Agent."""
    
    # Core LangGraph state
    is_last_step: IsLastStep
    
    # Agent-specific state fields
    changeme: str  # Output field from the original template