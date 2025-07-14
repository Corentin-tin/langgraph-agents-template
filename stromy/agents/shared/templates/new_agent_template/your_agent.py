"""
Your Agent - Template for creating new Stromy agents.

This is the main agent file that defines the LangGraph workflow.
Replace 'your_agent' with your actual agent name.
"""

import logging
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from .utils.state import YourAgentState, YourAgentConfiguration
from .utils.nodes import (
    initialize_files_list,
    initialize_prompt_template,
    extract_to_database
    # Add your custom nodes here, e.g.:
    # extract_from_documents  # if you implement it
)

logger = logging.getLogger(__name__)


def create_agent_graph():
    """Create and return the agent graph."""
    
    # Create the graph
    graph = StateGraph(YourAgentState)
    
    # Add nodes - using shared functions
    graph.add_node("initialize_files_list", initialize_files_list)
    graph.add_node("initialize_prompt_template", initialize_prompt_template)
    graph.add_node("extract_to_database", extract_to_database)
    
    # Add any agent-specific nodes here
    # graph.add_node("your_custom_node", your_custom_node_function)
    # graph.add_node("extract_from_documents", extract_from_documents)  # if you implement it
    
    # Define the workflow (customize this based on your agent's needs)
    graph.add_edge("initialize_files_list", "initialize_prompt_template")
    graph.add_edge("initialize_prompt_template", "extract_to_database")
    graph.add_edge("extract_to_database", END)
    
    # Example workflow with custom processing:
    # graph.add_edge("initialize_prompt_template", "extract_from_documents")
    # graph.add_edge("extract_from_documents", "extract_to_database")
    
    # Set entry point
    graph.set_entry_point("initialize_files_list")
    
    # Add memory
    memory = MemorySaver()
    
    # Compile the graph
    return graph.compile(checkpointer=memory)


# Create the agent instance
your_agent = create_agent_graph()

# Export for LangGraph discovery
graph = your_agent