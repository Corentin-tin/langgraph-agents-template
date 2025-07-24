"""LangGraph workflow for web sourcing.

This workflow orchestrates the web sourcing agent to perform comprehensive
web research based on project settings configuration.
"""

import logging
from typing import Dict, Any
from langgraph.graph import StateGraph, END

from .utils.state import WebSourcingWorkflowState, WebSourcingWorkflowConfiguration
from .utils.nodes import load_settings_node, run_web_sourcing_agent

logger = logging.getLogger(__name__)


# Create the workflow graph
web_sourcing_workflow = (
    StateGraph(WebSourcingWorkflowState, config_schema=WebSourcingWorkflowConfiguration)
    .add_node("load_settings", load_settings_node)
    .add_node("run_web_sourcing_agent", run_web_sourcing_agent)
    .add_edge("__start__", "load_settings")
    .add_edge("load_settings", "run_web_sourcing_agent")
    .add_edge("run_web_sourcing_agent", END)
    .compile(name="Web Sourcing Workflow")
)


def invoke_workflow(
    settings_file: str,
) -> Dict[str, Any]:
    """
    Invoke the web sourcing workflow.

    Args:
        settings_file: Path to the project settings YAML file
        
    Returns:
        Dictionary containing workflow results
    """
    # Create configuration with just the settings path
    config = {
        "configurable": {
            "settings_path": settings_file
        }
    }

    # Create initial state
    initial_state = WebSourcingWorkflowState()
    
    # Invoke the workflow
    return web_sourcing_workflow.invoke(initial_state, config=config)