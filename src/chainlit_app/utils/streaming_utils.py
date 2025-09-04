"""
Streaming utilities for Chainlit application.

This module provides utilities for handling real-time streaming
of responses from LangGraph agents to the Chainlit interface.
"""

import asyncio
import logging
from typing import AsyncGenerator, Any, Dict, Optional, Union, List
from collections import deque

import chainlit as cl
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage

# Initialize logger
logger = logging.getLogger(__name__)


class StreamingHandler:
    """Handles streaming responses and real-time updates for Chainlit."""
    
    def __init__(self):
        """Initialize the streaming handler."""
        self.active_streams: Dict[str, 'StreamContext'] = {}
        self.buffer_size = 1000  # Maximum number of tokens to buffer
    
    async def create_stream(self, session_id: str, message: cl.Message) -> 'StreamContext':
        """
        Create a new streaming context.
        
        Args:
            session_id: Session identifier
            message: Chainlit message object for streaming
            
        Returns:
            StreamContext for managing the stream
        """
        context = StreamContext(session_id, message, self.buffer_size)
        self.active_streams[session_id] = context
        
        logger.debug(f"Created stream context for session: {session_id}")
        return context
    
    def get_stream(self, session_id: str) -> Optional['StreamContext']:
        """
        Get existing stream context.
        
        Args:
            session_id: Session identifier
            
        Returns:
            StreamContext or None if not found
        """
        return self.active_streams.get(session_id)
    
    async def close_stream(self, session_id: str) -> bool:
        """
        Close and cleanup a stream context.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if stream was found and closed
        """
        if session_id in self.active_streams:
            context = self.active_streams[session_id]
            await context.close()
            del self.active_streams[session_id]
            
            logger.debug(f"Closed stream context for session: {session_id}")
            return True
        return False
    
    async def stream_agent_response(self, agent_graph, input_data: Dict[str, Any], 
                                  config: Dict[str, Any], session_id: str) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream responses from a LangGraph agent.
        
        Args:
            agent_graph: The LangGraph agent graph
            input_data: Input data for the agent
            config: Configuration for the agent run
            session_id: Session identifier
            
        Yields:
            Dictionary containing stream events and data
        """
        try:
            context = self.get_stream(session_id)
            if not context:
                logger.warning(f"No stream context found for session: {session_id}")
                return
            
            async for event in agent_graph.astream(input_data, config=config, stream_mode="messages"):
                # Process different types of events
                event_data = await self._process_stream_event(event, context)
                
                if event_data:
                    yield event_data
                    
        except Exception as e:
            logger.error(f"Error in agent response streaming: {str(e)}")
            yield {
                'type': 'error',
                'content': str(e),
                'session_id': session_id
            }
    
    async def _process_stream_event(self, event: Any, context: 'StreamContext') -> Optional[Dict[str, Any]]:
        """
        Process a single stream event.
        
        Args:
            event: Stream event from LangGraph
            context: Stream context
            
        Returns:
            Processed event data or None
        """
        try:
            if isinstance(event, BaseMessage):
                if isinstance(event, AIMessage) and event.content:
                    # AI message content
                    await context.add_content(event.content)
                    
                    return {
                        'type': 'content',
                        'content': event.content,
                        'message_type': 'ai',
                        'session_id': context.session_id
                    }
                    
                elif isinstance(event, HumanMessage):
                    return {
                        'type': 'content',
                        'content': event.content,
                        'message_type': 'human',
                        'session_id': context.session_id
                    }
            
            # Handle tool calls
            if hasattr(event, 'tool_calls') and event.tool_calls:
                return {
                    'type': 'tool_calls',
                    'tool_calls': event.tool_calls,
                    'session_id': context.session_id
                }
            
            # Handle metadata
            if hasattr(event, 'metadata') and event.metadata:
                return {
                    'type': 'metadata',
                    'metadata': event.metadata,
                    'session_id': context.session_id
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error processing stream event: {str(e)}")
            return None
    
    def get_active_streams(self) -> List[str]:
        """Get list of active stream session IDs."""
        return list(self.active_streams.keys())
    
    async def cleanup_inactive_streams(self, max_age_seconds: int = 3600) -> int:
        """
        Clean up inactive streams.
        
        Args:
            max_age_seconds: Maximum age for streams before cleanup
            
        Returns:
            Number of streams cleaned up
        """
        import time
        current_time = time.time()
        streams_to_close = []
        
        for session_id, context in self.active_streams.items():
            if current_time - context.created_at > max_age_seconds:
                streams_to_close.append(session_id)
        
        # Close inactive streams
        for session_id in streams_to_close:
            await self.close_stream(session_id)
        
        if streams_to_close:
            logger.info(f"Cleaned up {len(streams_to_close)} inactive streams")
        
        return len(streams_to_close)


class StreamContext:
    """Context for managing a single streaming session."""
    
    def __init__(self, session_id: str, message: cl.Message, buffer_size: int = 1000):
        """
        Initialize stream context.
        
        Args:
            session_id: Session identifier
            message: Chainlit message object
            buffer_size: Maximum buffer size for content
        """
        self.session_id = session_id
        self.message = message
        self.buffer_size = buffer_size
        self.content_buffer = deque(maxlen=buffer_size)
        self.total_content = ""
        self.is_active = True
        self.created_at = asyncio.get_event_loop().time() if hasattr(asyncio, 'get_event_loop') else 0
        
        # Streaming state
        self._streaming_lock = asyncio.Lock()
        self._last_update = 0
        self._update_interval = 0.1  # Minimum time between updates (seconds)
    
    async def add_content(self, content: str) -> None:
        """
        Add content to the stream buffer.
        
        Args:
            content: Content to add
        """
        async with self._streaming_lock:
            if not self.is_active:
                return
            
            self.content_buffer.append(content)
            self.total_content += content
            
            # Stream to UI if enough time has passed
            current_time = asyncio.get_event_loop().time() if hasattr(asyncio, 'get_event_loop') else 0
            if current_time - self._last_update >= self._update_interval:
                await self._stream_to_ui(content)
                self._last_update = current_time
    
    async def _stream_to_ui(self, content: str) -> None:
        """Stream content to the Chainlit UI."""
        try:
            if self.message and hasattr(self.message, 'stream_token'):
                await self.message.stream_token(content)
        except Exception as e:
            logger.error(f"Error streaming content to UI: {str(e)}")
    
    async def finalize(self) -> None:
        """Finalize the stream and send the complete message."""
        async with self._streaming_lock:
            if not self.is_active:
                return
            
            try:
                if self.message and hasattr(self.message, 'send'):
                    await self.message.send()
                
                logger.debug(f"Finalized stream for session {self.session_id} with {len(self.total_content)} characters")
                
            except Exception as e:
                logger.error(f"Error finalizing stream: {str(e)}")
            
            self.is_active = False
    
    async def close(self) -> None:
        """Close the stream context."""
        if self.is_active:
            await self.finalize()
        
        self.is_active = False
        logger.debug(f"Closed stream context for session: {self.session_id}")
    
    def get_buffer_content(self) -> str:
        """Get all content from the buffer."""
        return "".join(self.content_buffer)
    
    def get_total_content(self) -> str:
        """Get the total accumulated content."""
        return self.total_content
    
    def get_buffer_size_used(self) -> int:
        """Get the number of buffer slots used."""
        return len(self.content_buffer)
    
    def is_buffer_full(self) -> bool:
        """Check if the buffer is at capacity."""
        return len(self.content_buffer) >= self.buffer_size


class ResponseFormatter:
    """Utility for formatting streaming responses."""
    
    @staticmethod
    def format_tool_call(tool_call: Dict[str, Any]) -> str:
        """Format a tool call for display."""
        tool_name = tool_call.get('name', 'Unknown Tool')
        tool_args = tool_call.get('args', {})
        
        formatted = f"🔧 **Using {tool_name}**\n"
        if tool_args:
            formatted += f"*Arguments*: {tool_args}\n"
        
        return formatted
    
    @staticmethod
    def format_thinking_process(metadata: Dict[str, Any]) -> str:
        """Format thinking/reasoning process for display."""
        if 'reasoning' in metadata:
            return f"🤔 **Thinking**: {metadata['reasoning']}\n"
        return ""
    
    @staticmethod
    def format_sources(sources: List[Dict[str, Any]]) -> str:
        """Format source information for display."""
        if not sources:
            return ""
        
        formatted = "📚 **Sources**:\n"
        for i, source in enumerate(sources[:3], 1):  # Show max 3 sources
            doc_name = source.get('document', 'Unknown')
            page = source.get('page', 'N/A')
            
            formatted += f"{i}. {doc_name}"
            if page != 'N/A':
                formatted += f" (p. {page})"
            formatted += "\n"
        
        if len(sources) > 3:
            formatted += f"*... and {len(sources) - 3} more sources*\n"
        
        return formatted
    
    @staticmethod
    def format_error(error: str) -> str:
        """Format error message for display."""
        return f"❌ **Error**: {error}\n"
    
    @staticmethod
    def format_status_update(status: str) -> str:
        """Format status update for display."""
        status_emojis = {
            'thinking': '🤔',
            'processing': '⚙️',
            'retrieving': '🔍',
            'analyzing': '📊',
            'completing': '✅'
        }
        
        emoji = status_emojis.get(status.lower(), '🔄')
        return f"{emoji} **{status.title()}...**\n"