"""State and configuration definitions for the React Agent."""

from __future__ import annotations

from langgraph.graph import MessagesState
from langgraph.managed import IsLastStep
from typing_extensions import TypedDict


class ReactAgentState(MessagesState):
    """Represents the complete state of the React agent."""

    is_last_step: IsLastStep