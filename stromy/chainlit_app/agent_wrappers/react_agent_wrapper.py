"""
React Agent wrapper for Chainlit integration.

This module provides a Chainlit-compatible wrapper for the React Agent,
which is a conversational agent with tool calling capabilities.
"""

import logging
from typing import Dict, Any, List

import chainlit as cl
from langchain_core.messages import HumanMessage, AIMessage

from stromy.chainlit_app.agent_wrappers.base import AgentWrapper

# Initialize logger
logger = logging.getLogger(__name__)


class ReactAgentWrapper(AgentWrapper):
    """Chainlit wrapper for the React Agent."""
    
    def get_description(self) -> str:
        """Get a description of this agent's capabilities."""
        return (
            "A conversational agent with advanced tool calling capabilities. "
            "The React Agent can reason through complex problems, use various tools, "
            "and provide detailed responses with step-by-step thinking."
        )
    
    def get_capabilities(self) -> List[str]:
        """Get a list of this agent's capabilities."""
        return [
            "🔧 Tool calling and execution",
            "🧠 Multi-step reasoning and planning", 
            "💬 Dynamic conversation flow",
            "🎯 Context-aware responses",
            "⚡ Real-time problem solving",
            "🔍 Information retrieval and processing"
        ]
    
    def _create_agent_context(self) -> Dict[str, Any]:
        """Create the context object for the React Agent."""
        return {
            "model": "openai/gpt-4",
            "max_search_results": 10,
            "prompt_folder_path": "",  # Will use default
            "system_prompt": "",
        }

    async def process_message(self, message: cl.Message, session_data: Dict[str, Any]) -> None:
        """Process an incoming message through the React Agent."""
        if not self.validate_initialization():
            raise RuntimeError("Agent not properly initialized")
        
        try:
            # Format the message for the agent
            human_message = self._format_message_for_agent(message)
            
            # Get conversation history
            messages = self._get_session_messages(session_data)
            messages.append(human_message)
            
            # Create config and context for the agent
            config = self._create_runnable_config(cl.context.session.id)
            context = self._create_agent_context()
            
            # Show thinking indicator
            thinking_msg = cl.Message(content="🤔 **Thinking...**")
            await thinking_msg.send()
            
            # Execute the agent graph and get the final result
            response_content = ""
            tool_calls_made = []
            
            try:
                # Use invoke instead of streaming for simpler response handling
                result = await self._graph.ainvoke(
                    {"messages": messages}, 
                    config=config,
                    context=context
                )
                
                # Extract the last AI message from the result
                if "messages" in result and result["messages"]:
                    last_message = result["messages"][-1]
                    if hasattr(last_message, 'content') and last_message.content:
                        response_content = last_message.content
                        
                        # Check for tool calls
                        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                            for tool_call in last_message.tool_calls:
                                tool_calls_made.append({
                                    'name': tool_call.get('name', 'Unknown'),
                                    'args': tool_call.get('args', {})
                                })
                
                # Remove thinking message and send response
                await thinking_msg.remove()
                
                if response_content:
                    await cl.Message(content=response_content).send()
                    
                    # Show tool usage if any tools were called
                    if tool_calls_made:
                        await self._show_tool_usage(tool_calls_made)
                    
                    # Update session with the conversation
                    ai_message = AIMessage(content=response_content)
                    self._update_session_messages(session_data, human_message, ai_message)
                else:
                    await cl.Message(
                        content="🤔 I'm not sure how to respond to that. Could you try rephrasing your question?"
                    ).send()
                    
            except Exception as graph_error:
                await thinking_msg.remove()
                logger.error(f"Error executing graph: {str(graph_error)}")
                await cl.Message(
                    content=f"❌ **Agent Error**: {str(graph_error)}"
                ).send()
                
        except Exception as e:
            logger.error(f"Error processing message with React Agent: {str(e)}")
            await cl.Message(
                content=f"❌ **Error**: {str(e)}\n\nPlease try again or rephrase your question."
            ).send()
    
    async def _show_tool_usage(self, tool_calls: List[Dict[str, Any]]) -> None:
        """Display tool usage information to the user."""
        if not tool_calls:
            return
        
        tool_info = "🔧 **Tools Used:**\n\n"
        for i, tool_call in enumerate(tool_calls, 1):
            tool_name = tool_call.get('name', 'Unknown')
            tool_args = tool_call.get('args', {})
            
            tool_info += f"{i}. **{tool_name}**\n"
            if tool_args:
                tool_info += f"   *Arguments*: {tool_args}\n"
            tool_info += "\n"
        
        await cl.Message(content=tool_info).send()
    
    async def show_interface(self) -> None:
        """Show React Agent specific interface elements."""
        # Simple welcome message focused on the agent's purpose
        await cl.Message(
            content="🎯 **React Agent Ready!**\n\n"
                   "I'm a conversational agent with advanced reasoning and tool capabilities. "
                   "I can help you solve complex problems step by step.\n\n"
                   "💡 **What I can do:**\n"
                   "• Multi-step problem solving\n"
                   "• Tool calling and execution\n"
                   "• Research and information retrieval\n"
                   "• Dynamic conversation flow\n\n"
                   "Just ask me anything and I'll show you my reasoning process!"
        ).send()
    
    async def get_settings(self) -> Dict[str, Any]:
        """Get React Agent specific settings."""
        return {
            "max_iterations": {
                "type": "number",
                "value": 10,
                "min": 1,
                "max": 20,
                "step": 1,
                "description": "Maximum number of reasoning iterations"
            },
            "show_tool_details": {
                "type": "boolean", 
                "value": True,
                "description": "Show detailed information about tool usage"
            },
            "streaming_mode": {
                "type": "boolean",
                "value": True,
                "description": "Enable real-time response streaming"
            }
        }