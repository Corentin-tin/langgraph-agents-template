"""
Simple Agent wrapper for Chainlit integration.

This module provides a Chainlit-compatible wrapper for the New Simple Agent,
which serves as a basic template agent for simple interactions.
"""

import logging
from typing import Dict, Any, List

import chainlit as cl
from langchain_core.messages import HumanMessage, AIMessage

from stromy.chainlit_app.agent_wrappers.base import AgentWrapper

# Initialize logger
logger = logging.getLogger(__name__)


class SimpleAgentWrapper(AgentWrapper):
    """Chainlit wrapper for the New Simple Agent."""
    
    def get_description(self) -> str:
        """Get a description of this agent's capabilities."""
        return (
            "A simple, lightweight conversational agent perfect for basic interactions. "
            "Provides straightforward responses and serves as a template for building "
            "more complex agents."
        )
    
    def get_capabilities(self) -> List[str]:
        """Get a list of this agent's capabilities."""
        return [
            "💬 Basic conversation handling",
            "❓ Simple query processing",
            "📋 Template-based responses",
            "⚡ Lightweight interactions",
            "🎯 Straightforward Q&A",
            "🔧 Extensible architecture"
        ]
    
    async def process_message(self, message: cl.Message, session_data: Dict[str, Any]) -> None:
        """Process an incoming message through the Simple Agent."""
        if not self.validate_initialization():
            raise RuntimeError("Agent not properly initialized")
        
        try:
            # Format the message for the agent
            human_message = self._format_message_for_agent(message)
            
            # Get conversation history
            messages = self._get_session_messages(session_data)
            messages.append(human_message)
            
            # Create config for the agent
            config = self._create_runnable_config(cl.context.session.id)
            
            # Show processing indicator
            processing_msg = cl.Message(content="💭 **Thinking...**")
            await processing_msg.send()
            
            # Execute the agent graph
            response_content = ""
            
            async for event in self._graph.astream(
                {"messages": messages},
                config=config,
                stream_mode="messages"
            ):
                if hasattr(event, 'content') and event.content:
                    if isinstance(event, AIMessage):
                        if event.content and not response_content:
                            # First response - remove processing message
                            await processing_msg.remove()
                            
                        if event.content:
                            response_content += event.content
            
            # Send the response
            if response_content:
                await cl.Message(content=response_content).send()
                
                # Update session with the conversation
                ai_message = AIMessage(content=response_content)
                self._update_session_messages(session_data, human_message, ai_message)
            else:
                await processing_msg.remove()
                await cl.Message(
                    content="🤔 I'm not sure how to respond to that. Could you try asking something else?"
                ).send()
                
        except Exception as e:
            logger.error(f"Error processing message with Simple Agent: {str(e)}")
            await cl.Message(
                content=f"❌ **Error**: {str(e)}\n\nPlease try again with a different question."
            ).send()
    
    async def show_interface(self) -> None:
        """Show Simple Agent specific interface elements."""
        # Show capabilities and usage instructions
        interface_text = "🎯 **Simple Agent Capabilities:**\n\n"
        for capability in self.get_capabilities():
            interface_text += f"• {capability}\n"
        
        interface_text += (
            "\n💡 **Perfect for:**\n"
            "• Quick questions and answers\n"
            "• Basic conversational interactions\n"
            "• Testing and development\n"
            "• Learning how agents work\n\n"
            "🚀 **Getting started:**\n"
            "Just ask me anything! I'll provide straightforward, helpful responses."
        )
        
        await cl.Message(content=interface_text).send()
    
    async def get_settings(self) -> Dict[str, Any]:
        """Get Simple Agent specific settings."""
        return {
            "response_style": {
                "type": "select",
                "value": "friendly",
                "options": ["concise", "friendly", "detailed"],
                "description": "Choose response style"
            },
            "show_processing": {
                "type": "boolean",
                "value": True,
                "description": "Show thinking indicator while processing"
            }
        }