"""State definitions for the Retrieval Agent."""

from __future__ import annotations

from typing import List
from typing_extensions import Annotated

from langchain_core.documents import Document
from langgraph.graph import MessagesState, add_messages
from langgraph.managed import IsLastStep


def add_queries(existing: List[str], new: List[str]) -> List[str]:
    """Combine existing queries with new queries.

    Args:
        existing (List[str]): The current list of queries in the state.
        new (List[str]): The new queries to be added.

    Returns:
        List[str]: A new list containing all queries from both input sequences.
    """
    return list(existing) + list(new)


class RetrievalAgentState(MessagesState):
    """Complete state for the Retrieval Agent.
    
    This state extends MessagesState to include retrieval-specific fields
    for managing search queries and retrieved documents.
    """
    
    # Core LangGraph state management
    is_last_step: IsLastStep

    # Retrieval-specific state fields
    queries: Annotated[List[str], add_queries]
    """A list of search queries that the agent has generated."""

    retrieved_docs: List[Document]
    """Populated by the retriever. This is a list of documents that the agent can reference."""