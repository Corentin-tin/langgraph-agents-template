"""
Main Chainlit application for Stromy agents.

This module provides a web interface for interacting with LangGraph agents
through Chainlit, with support for agent selection, session management,
and streaming responses.
"""

import json
import logging
import sys
from pathlib import Path
from typing import Dict, Any, Optional

import chainlit as cl
from langchain_core.messages import HumanMessage
from langchain.schema.runnable.config import RunnableConfig

from stromy.chainlit_app.utils.session_manager import SessionManager
from stromy.chainlit_app.utils.streaming_utils import StreamingHandler
from stromy.chainlit_app.agent_wrappers.base import AgentWrapper
from stromy.chainlit_app.agent_selector import AgentSelector

# Initialize logger
logger = logging.getLogger(__name__)

# Global instances
session_manager = SessionManager()
agent_selector = AgentSelector()
streaming_handler = StreamingHandler()


@cl.on_chat_start
async def on_chat_start():
    """Initialize chat session with agent selection."""
    logger.info("Starting new chat session")
    
    # Initialize session
    session_id = cl.context.session.id
    session_manager.create_session(session_id)
    
    # Show agent selection interface
    await agent_selector.show_selection_ui()
    
    # Set welcome message
    welcome_msg = cl.Message(
        content="🤖 **Welcome to Stromy Agents!**\n\n"
                "Please select an agent to get started. Each agent has different capabilities:\n\n"
                "• **React Agent**: Conversational agent with tool calling\n"
                "• **Retrieval Agent**: Document-based Q&A with RAG\n"
                "• **Memory Agent**: Persistent conversation memory\n"
                "• **Data Enrichment Agent**: Data processing and enrichment\n"
                "• **New Simple Agent**: Basic template agent\n"
                "• **CF Miner**: Context-free document mining\n\n"
                "Click on an agent button above to begin!"
    )
    await welcome_msg.send()


@cl.on_message
async def on_message(message: cl.Message):
    """Handle incoming messages."""
    session_id = cl.context.session.id
    session_data = session_manager.get_session(session_id)
    
    if not session_data or not session_data.get("current_agent"):
        # No agent selected
        await cl.Message(
            content="⚠️ Please select an agent first using the buttons above!"
        ).send()
        return
    
    try:
        # Get current agent wrapper
        agent_wrapper = session_data["agent_wrapper"]
        
        # Process message through the selected agent
        await agent_wrapper.process_message(message, session_data)
        
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        await cl.Message(
            content=f"❌ **Error**: {str(e)}\n\n"
                   "Please try again or select a different agent."
        ).send()


@cl.on_settings_update
async def on_settings_update(settings: Dict[str, Any]):
    """Handle settings updates."""
    session_id = cl.context.session.id
    session_manager.update_session_settings(session_id, settings)
    
    await cl.Message(
        content="✅ Settings updated successfully!"
    ).send()


@cl.action_callback("select_agent")
async def on_agent_select(action: cl.Action):
    """Handle agent selection."""
    agent_name = action.payload.get("agent_name")
    session_id = cl.context.session.id
    
    try:
        # Load the selected agent
        agent_wrapper = await agent_selector.load_agent(agent_name)
        
        # Update session with selected agent
        session_manager.set_current_agent(session_id, agent_name, agent_wrapper)
        
        # Send confirmation message
        await cl.Message(
            content=f"🎯 **{agent_name.replace('_', ' ').title()} selected!**\n\n"
                   f"You can now start chatting. Type your message below to begin.\n\n"
                   f"*Agent Description*: {agent_wrapper.get_description()}"
        ).send()
        
        # Show agent-specific UI if needed
        await agent_wrapper.show_interface()
        
    except Exception as e:
        logger.error(f"Error selecting agent {agent_name}: {str(e)}")
        await cl.Message(
            content=f"❌ **Error loading {agent_name}**: {str(e)}\n\n"
                   "Please try selecting a different agent."
        ).send()


# File upload handling (fallback for older Chainlit versions)
async def handle_file_upload(files: list):
    """Handle file uploads (manual implementation)."""
    session_id = cl.context.session.id
    session_data = session_manager.get_session(session_id)
    
    if not session_data or not session_data.get("agent_wrapper"):
        await cl.Message(
            content="⚠️ Please select an agent first before uploading files!"
        ).send()
        return
    
    try:
        agent_wrapper = session_data["agent_wrapper"]
        
        # Process uploaded files through the agent wrapper
        await agent_wrapper.handle_file_upload(files, session_data)
        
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