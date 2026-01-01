"""
Main Chainlit application for Stromy agents.

This module provides a web interface for interacting with LangGraph agents
through Chainlit, with support for agent profiles, session management,
and streaming responses.
"""

import json
import logging
import sys
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, List

# Initialize Arize AX tracing before importing LangChain/LangGraph components
# This must be done early to ensure all operations are traced
from src.utils.tracing import setup_tracing
setup_tracing()

import chainlit as cl
from langchain_core.messages import HumanMessage
from langchain.schema.runnable.config import RunnableConfig

from src.chainlit_app.utils.streaming_utils import StreamingHandler
from src.chainlit_app.agent_wrappers.base import AgentWrapper
from src.chainlit_app.agent_wrappers import get_wrapper_for_agent

# Initialize logger
logger = logging.getLogger(__name__)

# Global instances
streaming_handler = StreamingHandler()


def _load_agents_config() -> Dict[str, Any]:
    """Load agents configuration from agents_config.yaml."""
    try:
        config_path = Path(__file__).parent / "config" / "agents_config.yaml"
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        return config.get('agents', {})
    except Exception as e:
        logger.error(f"Error loading agents config: {str(e)}")
        return {}


def _load_langgraph_config() -> Dict[str, Any]:
    """Load LangGraph configuration from langgraph.json."""
    try:
        current_path = Path(__file__).parent.parent.parent
        config_path = current_path / "langgraph.json"
        
        if not config_path.exists():
            # Try alternative paths
            alternative_paths = [
                current_path.parent / "langgraph.json",
                Path.cwd() / "langgraph.json",
            ]
            
            for path in alternative_paths:
                if path.exists():
                    config_path = path
                    break
        
        if config_path.exists():
            with open(config_path, 'r') as f:
                config = json.load(f)
            return config.get('graphs', {})
        
        logger.warning(f"langgraph.json not found")
        return {}
        
    except Exception as e:
        logger.error(f"Error loading langgraph config: {str(e)}")
        return {}


@cl.set_chat_profiles
async def chat_profile():
    """Set up chat profiles for different agents."""
    agents_config = _load_agents_config()
    langgraph_config = _load_langgraph_config()
    
    if not agents_config or not langgraph_config:
        return []
    
    profiles = []
    
    for agent_name, agent_info in agents_config.items():
        if agent_name in langgraph_config:
            display_name = agent_info.get('display_name', agent_name.replace('_', ' ').title())
            description = agent_info.get('description', '')
            icon = agent_info.get('icon', '🤖')
            category = agent_info.get('category', 'General')
            features = agent_info.get('features', [])
            
            # Create detailed markdown description
            markdown_desc = f"{icon} **{display_name}**\n\n{description}\n\n**Features:**\n"
            for feature in features[:3]:  # Show first 3 features
                markdown_desc += f"• {feature}\n"
            
            if category:
                markdown_desc += f"\n*Category: {category}*"
            
            profiles.append(
                cl.ChatProfile(
                    name=agent_name,
                    markdown_description=markdown_desc,
                    icon=icon
                )
            )
    
    return profiles


@cl.on_chat_start
async def on_chat_start():
    """Initialize chat session with selected agent profile."""
    logger.info("Starting new chat session")
    
    # Get the selected chat profile
    chat_profile = cl.user_session.get("chat_profile")
    
    if chat_profile:
        # Handle both string and object types for chat_profile (version compatibility)
        if isinstance(chat_profile, str):
            agent_name = chat_profile  # Direct string in older versions
        else:
            agent_name = chat_profile.name if hasattr(chat_profile, 'name') else str(chat_profile)
        
        logger.info(f"Initializing agent: {agent_name} (profile type: {type(chat_profile)})")
        
        try:
            # Load agent configuration
            langgraph_config = _load_langgraph_config()
            agents_config = _load_agents_config()
            
            if agent_name not in langgraph_config:
                raise ValueError(f"Agent '{agent_name}' not found in LangGraph configuration")
            
            # Get agent module path
            agent_module_path = langgraph_config[agent_name]
            
            # Load and initialize the agent wrapper
            agent_wrapper = await get_wrapper_for_agent(agent_name, agent_module_path)
            
            # Store agent information in user session
            cl.user_session.set("agent_wrapper", agent_wrapper)
            cl.user_session.set("agent_name", agent_name)
            cl.user_session.set("agent_config", agents_config.get(agent_name, {}))
            
            # Show agent-specific interface
            await agent_wrapper.show_interface()
            
            logger.info(f"Successfully initialized agent: {agent_name}")
            
        except Exception as e:
            logger.error(f"Error initializing agent {agent_name}: {str(e)}")
            await cl.Message(
                content=f"❌ **Error loading {agent_name}**: {str(e)}\n\n"
                       "Please try selecting a different agent."
            ).send()
    else:
        # No profile selected - show welcome message
        await cl.Message(
            content="🤖 **Welcome to Stromy Agents!**\n\n"
                   "Please select an agent from the profiles above to get started. "
                   "Each agent has specialized capabilities for different tasks."
        ).send()


@cl.on_message
async def on_message(message: cl.Message):
    """Handle incoming messages."""
    agent_wrapper = cl.user_session.get("agent_wrapper")
    
    if not agent_wrapper:
        # No agent selected
        await cl.Message(
            content="⚠️ Please select an agent profile first!"
        ).send()
        return
    
    try:
        # Create session data dict for compatibility with existing wrappers
        session_data = {
            'agent_wrapper': agent_wrapper,
            'agent_name': cl.user_session.get("agent_name"),
            'agent_config': cl.user_session.get("agent_config", {}),
            'messages': cl.user_session.get("messages", []),
            'documents_uploaded': cl.user_session.get("documents_uploaded", False),
            'uploaded_documents': cl.user_session.get("uploaded_documents", {}),
            'mining_documents': cl.user_session.get("mining_documents", []),
        }
        
        # Process message through the selected agent
        await agent_wrapper.process_message(message, session_data)
        
        # Update session with any changes made by the agent wrapper
        cl.user_session.set("messages", session_data.get('messages', []))
        cl.user_session.set("documents_uploaded", session_data.get('documents_uploaded', False))
        cl.user_session.set("uploaded_documents", session_data.get('uploaded_documents', {}))
        cl.user_session.set("mining_documents", session_data.get('mining_documents', []))
        
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        await cl.Message(
            content=f"❌ **Error**: {str(e)}\n\n"
                   "Please try again or check your agent configuration."
        ).send()


@cl.on_settings_update
async def on_settings_update(settings: Dict[str, Any]):
    """Handle settings updates."""
    # Store updated settings in user session
    agent_config = cl.user_session.get("agent_config", {})
    agent_config.update(settings)
    cl.user_session.set("agent_config", agent_config)
    
    await cl.Message(
        content="✅ Settings updated successfully!"
    ).send()


# File upload handling (fallback for older Chainlit versions)
async def handle_file_upload(files: list):
    """Handle file uploads."""
    agent_wrapper = cl.user_session.get("agent_wrapper")
    
    if not agent_wrapper:
        await cl.Message(
            content="⚠️ Please select an agent profile first before uploading files!"
        ).send()
        return
    
    try:
        # Create session data dict for compatibility with existing wrappers
        session_data = {
            'agent_wrapper': agent_wrapper,
            'agent_name': cl.user_session.get("agent_name"),
            'agent_config': cl.user_session.get("agent_config", {}),
            'messages': cl.user_session.get("messages", []),
            'documents_uploaded': cl.user_session.get("documents_uploaded", False),
            'uploaded_documents': cl.user_session.get("uploaded_documents", {}),
            'mining_documents': cl.user_session.get("mining_documents", []),
        }
        
        # Process uploaded files through the agent wrapper
        await agent_wrapper.handle_file_upload(files, session_data)
        
        # Update session with any changes made by the agent wrapper
        cl.user_session.set("documents_uploaded", session_data.get('documents_uploaded', False))
        cl.user_session.set("uploaded_documents", session_data.get('uploaded_documents', {}))
        cl.user_session.set("mining_documents", session_data.get('mining_documents', []))
        
    except Exception as e:
        logger.error(f"Error handling file upload: {str(e)}")
        await cl.Message(
            content=f"❌ **File Upload Error**: {str(e)}"
        ).send()


if __name__ == "__main__":
    # This allows running the app directly for development
    import chainlit.cli
    import sys
    
    # Add the app path to command line arguments
    sys.argv = ["chainlit", "run", __file__, "--host", "0.0.0.0", "--port", "8000"]
    chainlit.cli.main()