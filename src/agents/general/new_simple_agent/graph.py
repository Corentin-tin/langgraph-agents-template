"""
New Simple Agent - A basic LangGraph agent template

This module defines a LangGraph StateGraph for simple conversational interactions.
This agent serves as a clean template for building custom agents.
"""

import logging
from langgraph.graph import StateGraph

from .utils.state import NewSimpleAgentState
from .utils.context import NewSimpleAgentContext
from .utils.nodes import call_model, route_model_output, tools_node

logger = logging.getLogger(__name__)

# Create the graph builder
builder = StateGraph(NewSimpleAgentState, context_schema=NewSimpleAgentContext)

# Add nodes
builder.add_node(call_model)
builder.add_node("tools", tools_node)

# Define flow
builder.add_edge("__start__", "call_model")
builder.add_conditional_edges("call_model", route_model_output)
builder.add_edge("tools", "call_model")

# Compile the graph
graph = builder.compile(name="New Simple Agent")