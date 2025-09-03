"""
Agent wrapper modules for Chainlit integration.

This module provides wrapper classes for different LangGraph agents
to integrate them with Chainlit's web interface.
"""

import logging
from typing import Dict, Type

from stromy.chainlit_app.agent_wrappers.base import AgentWrapper
from stromy.chainlit_app.agent_wrappers.react_agent_wrapper import ReactAgentWrapper
from stromy.chainlit_app.agent_wrappers.retrieval_agent_wrapper import RetrievalAgentWrapper
from stromy.chainlit_app.agent_wrappers.memory_agent_wrapper import MemoryAgentWrapper
from stromy.chainlit_app.agent_wrappers.simple_agent_wrapper import SimpleAgentWrapper
from stromy.chainlit_app.agent_wrappers.data_enrichment_wrapper import DataEnrichmentAgentWrapper
from stromy.chainlit_app.agent_wrappers.cf_miner_wrapper import CFMinerWrapper

# Initialize logger
logger = logging.getLogger(__name__)

# Registry mapping agent names to their wrapper classes
AGENT_WRAPPERS: Dict[str, Type[AgentWrapper]] = {
    "react_agent": ReactAgentWrapper,
    "retrieval_agent": RetrievalAgentWrapper,
    "memory_agent": MemoryAgentWrapper,
    "new_simple_agent": SimpleAgentWrapper,
    "data_enrichment_agent": DataEnrichmentAgentWrapper,
    "cf_miner": CFMinerWrapper,
}


async def get_wrapper_for_agent(agent_name: str, agent_module_path: str) -> AgentWrapper:
    """
    Get the appropriate wrapper for the specified agent.
    
    Args:
        agent_name: Name of the agent
        agent_module_path: Python module path to the agent graph
        
    Returns:
        Initialized agent wrapper instance
        
    Raises:
        ValueError: If agent_name is not supported
        Exception: If wrapper initialization fails
    """
    if agent_name not in AGENT_WRAPPERS:
        raise ValueError(f"No wrapper available for agent: {agent_name}")
    
    try:
        # Get the wrapper class
        wrapper_class = AGENT_WRAPPERS[agent_name]
        
        # Create wrapper instance
        wrapper = wrapper_class(agent_name, agent_module_path)
        
        # Initialize the wrapper
        await wrapper.initialize()
        
        logger.info(f"Successfully created wrapper for agent: {agent_name}")
        return wrapper
        
    except Exception as e:
        logger.error(f"Error creating wrapper for {agent_name}: {str(e)}")
        raise


def get_available_agent_types() -> list[str]:
    """Get list of available agent types that have wrappers."""
    return list(AGENT_WRAPPERS.keys())


def is_agent_supported(agent_name: str) -> bool:
    """Check if an agent type is supported by the wrapper system."""
    return agent_name in AGENT_WRAPPERS