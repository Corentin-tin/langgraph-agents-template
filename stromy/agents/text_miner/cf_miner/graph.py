"""
CF Miner Agent - Context-free document extraction with parallel processing

This module defines a LangGraph StateGraph for extracting information from documents
following a structured specification with parallel processing capabilities.
"""

import logging
from langgraph.graph import StateGraph

from .utils.state import CFMinerState
from .utils.context import CFMinerContext
from .utils.nodes import (
    initialize_files_list,
    extract_from_documents,
    extract_to_database,
)

logger = logging.getLogger(__name__)

# Create the graph builder
builder = StateGraph(CFMinerState, context_schema=CFMinerContext)

# Add nodes
builder.add_node("initialize_files_list", initialize_files_list)
builder.add_node("extract_from_documents", extract_from_documents)
builder.add_node("extract_to_database", extract_to_database)

# Define flow (simplified without prompt initialization)
builder.add_edge("__start__", "initialize_files_list")
builder.add_edge("initialize_files_list", "extract_from_documents")
builder.add_edge("extract_from_documents", "extract_to_database")
builder.add_edge("extract_to_database", "__end__")

# Compile the graph
graph = builder.compile(name="CF Miner Agent")