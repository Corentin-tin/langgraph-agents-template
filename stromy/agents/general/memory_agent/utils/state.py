"""State and configuration definitions for the Memory Agent."""

from __future__ import annotations

from langgraph.graph import MessagesState
from langgraph.managed import IsLastStep


class MemoryAgentState(MessagesState):
    """Represents the complete state of the Memory agent."""

    is_last_step: IsLastStep


__all__ = [
    "MemoryAgentState",
]