"""
Memory Agent - A conversational agent with persistent memory capabilities.

This module defines a LangGraph StateGraph that creates a conversational agent
capable of storing and retrieving user memories across conversations.
"""

import logging
from langgraph.graph import END, StateGraph

from .utils.state import MemoryAgentState
from .utils.context import MemoryAgentContext
from .utils.nodes import call_model, store_memory, route_message

# Initialize logger
logger = logging.getLogger(__name__)

# Define the Memory Agent graph
builder = StateGraph(MemoryAgentState, context_schema=MemoryAgentContext)

# Define the flow of the memory extraction process
builder.add_node(call_model)
builder.add_edge("__start__", "call_model")
builder.add_node(store_memory)
builder.add_conditional_edges("call_model", route_message, ["store_memory", END])
# Right now, we're returning control to the user after storing a memory
# Depending on the model, you may want to route back to the model
# to let it first store memories, then generate a response
builder.add_edge("store_memory", "call_model")

# Compile the builder into an executable graph
graph = builder.compile(name="Memory Agent")