"""
Agent selection component for Chainlit interface.

This module handles the UI and logic for selecting and loading
different LangGraph agents dynamically.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List

import chainlit as cl

# Initialize logger
logger = logging.getLogger(__name__)


class AgentSelector:
    """Handles agent selection and loading functionality."""
    
    def __init__(self):
        """Initialize the agent selector."""
        self.agents_config = self._load_agents_config()
        self._agent_cache: Dict[str, Any] = {}
    
    def _load_agents_config(self) -> Dict[str, Any]:
        """Load agents configuration from langgraph.json."""
        try:
            # Look for langgraph.json in the project root
            current_path = Path(__file__).parent.parent.parent
            config_path = current_path / "langgraph.json"
            
            # Alternative paths to check
            alternative_paths = [
                current_path.parent / "langgraph.json",  # In case we're one level too deep
                Path.cwd() / "langgraph.json",  # Current working directory
                Path("/Users/merlecorentin/Desktop/Stromy/langgraph.json")  # Absolute path as fallback
            ]
            
            paths_to_try = [config_path] + alternative_paths
            
            for path in paths_to_try:
                if path.exists():
                    logger.info(f"Found langgraph.json at {path}")
                    with open(path, 'r') as f:
                        config = json.load(f)
                    return config.get('graphs', {})
            
            logger.warning(f"langgraph.json not found in any of: {[str(p) for p in paths_to_try]}")
            return {}
            
        except Exception as e:
            logger.error(f"Error loading agents config: {str(e)}")
            return {}
    
    def get_available_agents(self) -> List[str]:
        """Get list of available agent names."""
        return list(self.agents_config.keys())
    
    async def show_selection_ui(self) -> None:
        """Display the agent selection interface."""
        if not self.agents_config:
            await cl.Message(
                content="❌ **No agents found!**\n\n"
                       "Please ensure your `langgraph.json` file is properly configured."
            ).send()
            return
        
        # Create action buttons for each agent
        actions = []
        for agent_name in self.agents_config.keys():
            # Format agent name for display
            display_name = agent_name.replace('_', ' ').title()
            
            # Create action button
            action = cl.Action(
                name="select_agent",
                payload={"agent_name": agent_name},
                label=display_name,
                icon="play"
            )
            actions.append(action)
        
        # Send message with action buttons
        if actions:
            await cl.Message(
                content="🔧 **Available Agents:**\n\nClick on an agent to get started:",
                actions=actions
            ).send()
    
    async def load_agent(self, agent_name: str) -> 'AgentWrapper':
        """Load and return an agent wrapper for the specified agent."""
        if agent_name not in self.agents_config:
            raise ValueError(f"Agent '{agent_name}' not found in configuration")
        
        # Check cache first
        if agent_name in self._agent_cache:
            logger.info(f"Using cached agent: {agent_name}")
            return self._agent_cache[agent_name]
        
        try:
            # Import the agent wrapper dynamically
            agent_wrapper = await self._import_agent_wrapper(agent_name)
            
            # Cache the wrapper
            self._agent_cache[agent_name] = agent_wrapper
            
            logger.info(f"Successfully loaded agent: {agent_name}")
            return agent_wrapper
            
        except Exception as e:
            logger.error(f"Error loading agent {agent_name}: {str(e)}")
            raise
    
    async def _import_agent_wrapper(self, agent_name: str) -> 'AgentWrapper':
        """Import and initialize the appropriate agent wrapper."""
        # Import the specific wrapper for this agent
        from stromy.chainlit_app.agent_wrappers import get_wrapper_for_agent
        
        # Get the agent module path from config
        agent_module_path = self.agents_config[agent_name]
        
        # Create and return the wrapper
        wrapper = await get_wrapper_for_agent(agent_name, agent_module_path)
        
        return wrapper
    
    def get_agent_description(self, agent_name: str) -> str:
        """Get description for the specified agent."""
        descriptions = {
            "react_agent": "Conversational agent with advanced tool calling capabilities for complex tasks",
            "retrieval_agent": "Document-based question answering using RAG (Retrieval Augmented Generation)",
            "memory_agent": "Agent with persistent memory for maintaining conversation context",
            "data_enrichment_agent": "Specialized in data processing, enrichment, and transformation tasks",
            "new_simple_agent": "Basic template agent for simple conversational interactions",
            "cf_miner": "Context-free document mining agent for extracting insights from documents"
        }
        
        return descriptions.get(agent_name, f"LangGraph agent: {agent_name}")
    
    def get_agent_capabilities(self, agent_name: str) -> List[str]:
        """Get list of capabilities for the specified agent."""
        capabilities = {
            "react_agent": [
                "Tool calling and execution",
                "Multi-step reasoning",
                "Dynamic conversation flow",
                "Context-aware responses"
            ],
            "retrieval_agent": [
                "Document upload and processing",
                "Vector search and retrieval",
                "Question answering over documents",
                "Citation and source tracking"
            ],
            "memory_agent": [
                "Persistent conversation memory",
                "Context retention across sessions",
                "Long-term information storage",
                "Memory-based personalization"
            ],
            "data_enrichment_agent": [
                "Data processing and transformation",
                "Data validation and cleaning",
                "Format conversion and enrichment",
                "Structured data extraction"
            ],
            "new_simple_agent": [
                "Basic conversation handling",
                "Simple query processing",
                "Template-based responses",
                "Lightweight interactions"
            ],
            "cf_miner": [
                "Document analysis and mining",
                "Context-free text extraction",
                "Pattern recognition in documents",
                "Structured information extraction"
            ]
        }
        
        return capabilities.get(agent_name, ["General purpose agent functionality"])
    
    async def refresh_agents(self) -> None:
        """Refresh the agents configuration and clear cache."""
        self.agents_config = self._load_agents_config()
        self._agent_cache.clear()
        
        logger.info("Agents configuration refreshed")
        
        await cl.Message(
            content="🔄 **Agents refreshed!**\n\n"
                   "Available agents have been reloaded from configuration."
        ).send()