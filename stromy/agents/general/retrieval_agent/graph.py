"""
Retrieval Agent - A conversational agent with document retrieval capabilities.

This module defines a LangGraph StateGraph that creates a retrieval-augmented generation (RAG)
agent capable of answering questions by retrieving relevant documents from a vector store
and generating responses based on the retrieved content.
"""

import logging
from langgraph.graph import StateGraph

from .utils.state import RetrievalAgentState
from .utils.context import RetrievalAgentContext
from .utils.nodes import generate_query, retrieve, respond, route_model_output

# Initialize logger
logger = logging.getLogger(__name__)

# Define the Retrieval Agent graph
builder = StateGraph(RetrievalAgentState, context_schema=RetrievalAgentContext)

# Add nodes for the retrieval pipeline
builder.add_node("generate_query", generate_query)
builder.add_node("retrieve", retrieve)
builder.add_node("respond", respond)

# Set the entrypoint as `generate_query`
# This means that this node is the first one called
builder.add_edge("__start__", "generate_query")

# Define the linear flow of the retrieval pipeline
builder.add_edge("generate_query", "retrieve")
builder.add_edge("retrieve", "respond")

# Add a conditional edge from `respond` to determine the next step
builder.add_conditional_edges("respond", route_model_output)

# Compile the builder into an executable graph
graph = builder.compile(name="Retrieval Agent")