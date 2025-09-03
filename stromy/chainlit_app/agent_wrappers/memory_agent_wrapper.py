"""
Memory Agent wrapper for Chainlit integration.

This module provides a Chainlit-compatible wrapper for the Memory Agent,
which maintains persistent conversation memory across sessions.
"""

import logging
from typing import Dict, Any, List

import chainlit as cl
from langchain_core.messages import HumanMessage, AIMessage

from stromy.chainlit_app.agent_wrappers.base import AgentWrapper

# Initialize logger
logger = logging.getLogger(__name__)


class MemoryAgentWrapper(AgentWrapper):
    """Chainlit wrapper for the Memory Agent."""
    
    def __init__(self, agent_name: str, agent_module_path: str):
        """Initialize the memory agent wrapper."""
        super().__init__(agent_name, agent_module_path)
        self.memory_storage: Dict[str, Any] = {}
    
    def get_description(self) -> str:
        """Get a description of this agent's capabilities."""
        return (
            "An intelligent agent with persistent memory capabilities. "
            "Remembers your conversations, preferences, and context across sessions. "
            "Provides personalized responses based on accumulated knowledge about you."
        )
    
    def get_capabilities(self) -> List[str]:
        """Get a list of this agent's capabilities."""
        return [
            "🧠 Persistent conversation memory",
            "🔄 Context retention across sessions",
            "💾 Long-term information storage",
            "👤 Memory-based personalization",
            "📝 Important information tracking",
            "🎯 Context-aware responses"
        ]
    
    async def process_message(self, message: cl.Message, session_data: Dict[str, Any]) -> None:
        """Process an incoming message through the Memory Agent."""
        if not self.validate_initialization():
            raise RuntimeError("Agent not properly initialized")
        
        try:
            # Load existing memory for this session
            session_id = cl.context.session.id
            await self._load_session_memory(session_id, session_data)
            
            # Format the message for the agent
            human_message = self._format_message_for_agent(message)
            
            # Get conversation history including memory context
            messages = self._get_session_messages(session_data)
            messages.append(human_message)
            
            # Create config for the agent
            config = self._create_runnable_config(session_id)
            
            # Show memory processing indicator
            memory_msg = cl.Message(content="🧠 **Accessing memory and processing...**")
            await memory_msg.send()
            
            # Execute the agent graph
            response_content = ""
            memory_updates = []
            
            async for event in self._graph.astream(
                {"messages": messages},
                config=config,
                stream_mode="messages"
            ):
                if hasattr(event, 'content') and event.content:
                    if isinstance(event, AIMessage):
                        if event.content and not response_content:
                            # First response - update memory message
                            await memory_msg.remove()
                            
                        if event.content:
                            response_content += event.content
                            
                        # Extract memory updates if available
                        if hasattr(event, 'metadata') and event.metadata:
                            memory_info = event.metadata.get('memory_updates', [])
                            memory_updates.extend(memory_info)
            
            # Stream the response
            if response_content:
                final_answer = cl.Message(content="")
                await final_answer.stream_token(response_content)
                await final_answer.send()
                
                # Process memory updates
                if memory_updates:
                    await self._process_memory_updates(session_id, memory_updates, session_data)
                
                # Show memory status if requested
                if any(word in message.content.lower() for word in ['remember', 'memory', 'forget']):
                    await self._show_memory_status(session_id, session_data)
                
                # Update session with the conversation
                ai_message = AIMessage(content=response_content)
                self._update_session_messages(session_data, human_message, ai_message)
                
                # Save memory state
                await self._save_session_memory(session_id, session_data)
            else:
                await memory_msg.remove()
                await cl.Message(
                    content="🤔 I'm having trouble processing that with my current memory state. "
                           "Could you try rephrasing?"
                ).send()
                
        except Exception as e:
            logger.error(f"Error processing message with Memory Agent: {str(e)}")
            await cl.Message(
                content=f"❌ **Error**: {str(e)}\n\nPlease try again. Your memory state has been preserved."
            ).send()
    
    async def _load_session_memory(self, session_id: str, session_data: Dict[str, Any]) -> None:
        """Load existing memory for the session."""
        try:
            # Check if memory exists for this session
            if session_id in self.memory_storage:
                session_data['memory'] = self.memory_storage[session_id]
                logger.info(f"Loaded existing memory for session {session_id}")
            else:
                # Initialize empty memory
                session_data['memory'] = {
                    'facts': [],
                    'preferences': {},
                    'conversation_history': [],
                    'important_topics': []
                }
                logger.info(f"Initialized new memory for session {session_id}")
                
        except Exception as e:
            logger.error(f"Error loading memory for session {session_id}: {str(e)}")
            # Initialize with empty memory on error
            session_data['memory'] = {
                'facts': [],
                'preferences': {},
                'conversation_history': [],
                'important_topics': []
            }
    
    async def _save_session_memory(self, session_id: str, session_data: Dict[str, Any]) -> None:
        """Save memory state for the session."""
        try:
            if 'memory' in session_data:
                self.memory_storage[session_id] = session_data['memory']
                logger.info(f"Saved memory state for session {session_id}")
        except Exception as e:
            logger.error(f"Error saving memory for session {session_id}: {str(e)}")
    
    async def _process_memory_updates(self, session_id: str, memory_updates: List[Dict[str, Any]], 
                                    session_data: Dict[str, Any]) -> None:
        """Process and apply memory updates from the agent."""
        try:
            memory = session_data.get('memory', {})
            
            for update in memory_updates:
                update_type = update.get('type')
                content = update.get('content')
                
                if update_type == 'fact' and content:
                    memory['facts'].append(content)
                elif update_type == 'preference' and content:
                    key = update.get('key', 'general')
                    memory['preferences'][key] = content
                elif update_type == 'topic' and content:
                    memory['important_topics'].append(content)
            
            # Keep memory size manageable
            if len(memory['facts']) > 50:
                memory['facts'] = memory['facts'][-50:]
            if len(memory['important_topics']) > 20:
                memory['important_topics'] = memory['important_topics'][-20:]
            
            session_data['memory'] = memory
            
            if memory_updates:
                await cl.Message(
                    content=f"🧠 **Memory Updated**: Added {len(memory_updates)} new items to memory"
                ).send()
                
        except Exception as e:
            logger.error(f"Error processing memory updates: {str(e)}")
    
    async def _show_memory_status(self, session_id: str, session_data: Dict[str, Any]) -> None:
        """Display current memory status."""
        memory = session_data.get('memory', {})
        
        memory_text = "🧠 **Memory Status:**\n\n"
        
        facts = memory.get('facts', [])
        preferences = memory.get('preferences', {})
        topics = memory.get('important_topics', [])
        
        memory_text += f"📝 **Facts Remembered**: {len(facts)}\n"
        memory_text += f"⚙️ **Preferences**: {len(preferences)}\n"
        memory_text += f"📌 **Important Topics**: {len(topics)}\n\n"
        
        if facts:
            memory_text += "**Recent Facts:**\n"
            for fact in facts[-3:]:  # Show last 3 facts
                memory_text += f"• {fact}\n"
            if len(facts) > 3:
                memory_text += f"• *... and {len(facts) - 3} more facts*\n"
            memory_text += "\n"
        
        if preferences:
            memory_text += "**Preferences:**\n"
            for key, value in list(preferences.items())[:3]:  # Show first 3 preferences
                memory_text += f"• **{key}**: {value}\n"
            if len(preferences) > 3:
                memory_text += f"• *... and {len(preferences) - 3} more preferences*\n"
        
        await cl.Message(content=memory_text).send()
    
    async def show_interface(self) -> None:
        """Show Memory Agent specific interface elements."""
        # Show capabilities and memory instructions
        interface_text = "🎯 **Memory Agent Capabilities:**\n\n"
        for capability in self.get_capabilities():
            interface_text += f"• {capability}\n"
        
        interface_text += (
            "\n🧠 **How memory works:**\n"
            "• The agent automatically remembers important information from our conversations\n"
            "• Facts, preferences, and topics are stored for future reference\n"
            "• Memory persists across sessions and helps personalize responses\n"
            "• Use commands like 'remember this' or 'what do you know about me?' to interact with memory\n\n"
            "💡 **Tips:**\n"
            "• Tell the agent about your preferences and interests\n"
            "• Ask 'what do you remember about me?' to see your memory status\n"
            "• Use 'remember that...' to explicitly store information\n"
            "• The agent learns from every conversation to serve you better"
        )
        
        await cl.Message(content=interface_text).send()
    
    async def get_settings(self) -> Dict[str, Any]:
        """Get Memory Agent specific settings."""
        return {
            "max_facts": {
                "type": "number",
                "value": 50,
                "min": 10,
                "max": 100,
                "step": 10,
                "description": "Maximum number of facts to remember"
            },
            "memory_persistence": {
                "type": "boolean",
                "value": True,
                "description": "Keep memory across sessions"
            },
            "show_memory_updates": {
                "type": "boolean",
                "value": True,
                "description": "Show notifications when memory is updated"
            },
            "auto_summarize": {
                "type": "boolean",
                "value": False,
                "description": "Automatically summarize long conversations"
            }
        }