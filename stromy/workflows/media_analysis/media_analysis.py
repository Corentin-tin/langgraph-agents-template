"""LangGraph workflow for issue analysis.

This workflow orchestrates multiple agents to analyze issues
in documents. Currently starts with the CF Miner agent and can be extended
to include additional agents."""

import logging
from typing import Dict, Any
from langgraph.graph import StateGraph, END

from .utils.state import IssueAnalysisState, IssueAnalysisConfiguration
from .utils.nodes import load_settings_node, run_cf_miner_agent

logger = logging.getLogger(__name__)


# Create the workflow graph
media_analysis_workflow = (
    StateGraph(IssueAnalysisState, config_schema=IssueAnalysisConfiguration)
    .add_node("load_settings", load_settings_node)
    .add_node("run_cf_miner_agent", run_cf_miner_agent)
    .add_edge("__start__", "load_settings")
    .add_edge("load_settings", "run_cf_miner_agent")
    .add_edge("run_cf_miner_agent", END)
    .compile(name="Issue Analysis Workflow")
)


def invoke_workflow(
    settings_file: str,
) -> Dict[str, Any]:
    """
    Invoke the issue analysis workflow.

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
    initial_state = IssueAnalysisState()
    
    # Invoke the workflow
    return media_analysis_workflow.invoke(initial_state, config=config)