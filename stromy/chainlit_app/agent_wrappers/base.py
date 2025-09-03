"""
Base agent wrapper for Chainlit integration.

This module defines the base class and interface for wrapping
LangGraph agents with Chainlit-specific functionality.
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional

import chainlit as cl
from langchain_core.messages import HumanMessage, BaseMessage
from langchain.schema.runnable.config import RunnableConfig

# Initialize logger
logger = logging.getLogger(__name__)


class AgentWrapper(ABC):
    """Base class for wrapping LangGraph agents with Chainlit functionality."""
    
    def __init__(self, agent_name: str, agent_module_path: str):
        """
        Initialize the agent wrapper.
        
        Args:
            agent_name: Name of the agent
            agent_module_path: Python module path to the agent graph
        """
        self.agent_name = agent_name
        self.agent_module_path = agent_module_path
        self._graph = None
        self._initialized = False
    
    async def initialize(self) -> None:
        """Initialize the agent graph and any required resources."""
        if self._initialized:
            return
            
        try:
            # Import the agent graph dynamically
            self._graph = await self._load_agent_graph()
            self._initialized = True
            logger.info(f"Initialized agent wrapper for {self.agent_name}")
            
        except Exception as e:
            logger.error(f"Error initializing agent {self.agent_name}: {str(e)}")
            raise
    
    async def _load_agent_graph(self):
        """Load the LangGraph agent from its module path."""
        try:
            # Parse module path (e.g., "stromy.agents.general.react_agent.graph:graph")
            module_path, graph_name = self.agent_module_path.split(':')
            
            # Import the module dynamically
            import importlib
            module = importlib.import_module(module_path)
            
            # Get the graph object
            graph = getattr(module, graph_name)
            
            return graph
            
        except Exception as e:
            logger.error(f"Error loading graph from {self.agent_module_path}: {str(e)}")
            raise
    
    def _create_agent_context(self) -> Dict[str, Any]:
        """Create the context object for the agent."""
        # Default context - can be overridden by specific agent wrappers
        return {}
    
    def _create_runnable_config(self, session_id: str) -> Dict[str, Any]:
        """Create a runnable config for the agent."""
        return {
            "configurable": {
                "thread_id": session_id,
                "session_id": session_id
            },
            "callbacks": [cl.LangchainCallbackHandler()]
        }
    
    @abstractmethod
    async def process_message(self, message: cl.Message, session_data: Dict[str, Any]) -> None:
        """
        Process an incoming message through the agent.
        
        Args:
            message: The Chainlit message object
            session_data: Current session data
        """
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """Get a description of this agent's capabilities."""
        pass
    
    @abstractmethod
    def get_capabilities(self) -> List[str]:
        """Get a list of this agent's capabilities."""
        pass
    
    async def show_interface(self) -> None:
        """Show agent-specific UI components (default implementation)."""
        # Default implementation - can be overridden by specific agents
        pass
    
    async def handle_file_upload(self, files: List, session_data: Dict[str, Any]) -> None:
        """
        Handle file uploads for this agent.
        
        Args:
            files: List of uploaded files
            session_data: Current session data
        """
        # Default implementation - can be overridden by agents that support files
        await cl.Message(
            content="📁 **File Upload**\n\n"
                   f"The {self.agent_name} doesn't currently support file uploads."
        ).send()
    
    def _format_message_for_agent(self, message: cl.Message) -> BaseMessage:
        """Format a Chainlit message for the agent."""
        return HumanMessage(content=message.content)
    
    async def _stream_response(self, response_stream, session_data: Dict[str, Any]) -> None:
        """Stream response tokens to the UI."""
        final_answer = cl.Message(content="")
        
        try:
            async for chunk in response_stream:
                if hasattr(chunk, 'content') and chunk.content:
                    await final_answer.stream_token(chunk.content)
            
            await final_answer.send()
            
        except Exception as e:
            logger.error(f"Error streaming response: {str(e)}")
            await cl.Message(
                content=f"❌ **Streaming Error**: {str(e)}"
            ).send()
    
    def _get_session_messages(self, session_data: Dict[str, Any]) -> List[BaseMessage]:
        """Get conversation history from session data."""
        return session_data.get('messages', [])
    
    def _update_session_messages(self, session_data: Dict[str, Any], 
                               human_message: BaseMessage, 
                               ai_response: BaseMessage) -> None:
        """Update session with new messages."""
        if 'messages' not in session_data:
            session_data['messages'] = []
        
        session_data['messages'].extend([human_message, ai_response])
        
        # Keep only last 50 messages to manage memory
        if len(session_data['messages']) > 50:
            session_data['messages'] = session_data['messages'][-50:]
    
    async def get_settings(self) -> Optional[Dict[str, Any]]:
        """Get agent-specific settings for the UI."""
        # Default implementation returns None
        # Can be overridden by specific agents
        return None
    
    def validate_initialization(self) -> bool:
        """Validate that the agent is properly initialized."""
        return self._initialized and self._graph is not None