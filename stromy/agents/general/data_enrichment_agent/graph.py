"""
Data Enrichment Agent - A sophisticated web research agent with reflection capabilities.

This module defines a LangGraph StateGraph that creates a research agent capable of
gathering comprehensive information from the web, validating its findings through
self-reflection, and iteratively improving results until satisfactory.
"""

import logging
from langgraph.graph import StateGraph

from .utils.state import DataEnrichmentAgentState
from .utils.context import DataEnrichmentAgentContext
from .utils.nodes import (
    call_agent_model,
    reflect,
    route_after_agent,
    route_after_checker,
    tools_node
)

logger = logging.getLogger(__name__)

# Create the graph builder
builder = StateGraph(DataEnrichmentAgentState, context_schema=DataEnrichmentAgentContext)

# Add nodes
builder.add_node("call_agent_model", call_agent_model)
builder.add_node("reflect", reflect)
builder.add_node("tools", tools_node)

# Define flow
builder.add_edge("__start__", "call_agent_model")
builder.add_conditional_edges("call_agent_model", route_after_agent)
builder.add_edge("tools", "call_agent_model")
builder.add_conditional_edges("reflect", route_after_checker)

# Compile the graph
graph = builder.compile(name="Data Enrichment Agent")