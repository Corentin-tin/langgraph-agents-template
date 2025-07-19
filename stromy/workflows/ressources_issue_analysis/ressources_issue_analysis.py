"""LangGraph workflow for resources issue analysis.

This workflow orchestrates multiple agents to analyze resources-related issues
in documents. Currently starts with the CF Miner agent and can be extended
to include additional agents.
"""

import logging
from typing import Dict, Any
from langgraph.graph import StateGraph, END

from .utils.state import ResourcesIssueAnalysisState, ResourcesIssueAnalysisConfiguration
from .utils.nodes import load_settings_node, run_cf_miner_agent

logger = logging.getLogger(__name__)


# Create the workflow graph
resources_issue_analysis_workflow = (
    StateGraph(ResourcesIssueAnalysisState, config_schema=ResourcesIssueAnalysisConfiguration)
    .add_node("load_settings", load_settings_node)
    .add_node("run_cf_miner_agent", run_cf_miner_agent)
    .add_edge("__start__", "load_settings")
    .add_edge("load_settings", "run_cf_miner_agent")
    .add_edge("run_cf_miner_agent", END)
    .compile(name="Resources Issue Analysis Workflow")
)


def invoke_workflow(
    settings_file: str,
) -> Dict[str, Any]:
    """
    Invoke the resources issue analysis workflow.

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
    initial_state = ResourcesIssueAnalysisState()
    
    # Invoke the workflow
    return resources_issue_analysis_workflow.invoke(initial_state, config=config)