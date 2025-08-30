"""
React Agent - A conversational agent with tool calling capabilities.

This module defines a LangGraph StateGraph that creates a conversational agent
capable of using tools to answer questions and perform tasks.
"""

import logging
from langgraph.graph import StateGraph

from .utils.state import ReactAgentState, ReactAgentInputState
from .utils.context import ReactAgentContext
from .utils.nodes import call_model, route_model_output, tools_node

# Initialize logger
logger = logging.getLogger(__name__)

# Define the React Agent graph
builder = StateGraph(ReactAgentState, input_schema=ReactAgentInputState, context_schema=ReactAgentContext)

# Define the two nodes we will cycle between
builder.add_node(call_model)
builder.add_node("tools", tools_node)

# Set the entrypoint as `call_model`
# This means that this node is the first one called
builder.add_edge("__start__", "call_model")

# Add a conditional edge to determine the next step after `call_model`
builder.add_conditional_edges(
    "call_model",
    # After call_model finishes running, the next node(s) are scheduled
    # based on the output from route_model_output
    route_model_output,
)

# Add a normal edge from `tools` to `call_model`
# This creates a cycle: after using tools, we always return to the model
builder.add_edge("tools", "call_model")

# Compile the builder into an executable graph
graph = builder.compile(name="React Agent")