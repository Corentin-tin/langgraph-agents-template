"""React Agent - A conversational agent with tool calling capabilities.

This agent uses LangGraph to create a conversational workflow that can
call tools to answer questions and perform tasks.

Tracing:
    To enable Arize AX tracing for this agent:

    >>> from src.utils.tracing import setup_tracing
    >>> setup_tracing()  # Call once before using the agent
    >>>
    >>> from src.agents.general.react_agent import graph
    >>> result = graph.invoke({"messages": [("user", "Hello!")]})

    See TRACING.md for detailed setup instructions.
"""

from .graph import graph

__all__ = ["graph"]
