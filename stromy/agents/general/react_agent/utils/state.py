"""State and configuration definitions for the React Agent."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages
from langgraph.managed import IsLastStep
from typing_extensions import Annotated


@dataclass
class ReactAgentInputState:
    """Defines the input state for the React agent."""

    messages: Annotated[Sequence[AnyMessage], add_messages] = field(
        default_factory=list
    )


@dataclass
class ReactAgentState(ReactAgentInputState):
    """Represents the complete state of the React agent."""

    is_last_step: IsLastStep = field(default=False)