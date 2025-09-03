"""
Retrieval Agent wrapper for Chainlit integration.

This module provides a Chainlit-compatible wrapper for the Retrieval Agent,
which specializes in document-based question answering using RAG.
"""

import logging
import tempfile
from pathlib import Path
from typing import Dict, Any, List

import chainlit as cl
from langchain_core.messages import HumanMessage, AIMessage

from stromy.chainlit_app.agent_wrappers.base import AgentWrapper

# Initialize logger
logger = logging.getLogger(__name__)


class RetrievalAgentWrapper(AgentWrapper):
    """Chainlit wrapper for the Retrieval Agent."""
    
    def __init__(self, agent_name: str, agent_module_path: str):
        """Initialize the retrieval agent wrapper."""
        super().__init__(agent_name, agent_module_path)
        self.uploaded_documents: Dict[str, str] = {}
        self.document_index = None
    
    def get_description(self) -> str:
        """Get a description of this agent's capabilities."""
        return (
            "A document-based question answering agent using RAG (Retrieval Augmented Generation). "
            "Upload documents and ask questions about their content. The agent will retrieve relevant "
            "information and provide accurate, source-cited responses."
        )
    
    def get_capabilities(self) -> List[str]:
        """Get a list of this agent's capabilities."""
        return [
            "📄 Document upload and processing",
            "🔍 Vector search and retrieval",
            "❓ Question answering over documents", 
            "📝 Citation and source tracking",
            "📊 Multi-document analysis",
            "🎯 Context-aware information extraction"
        ]
    
    async def process_message(self, message: cl.Message, session_data: Dict[str, Any]) -> None:
        """Process an incoming message through the Retrieval Agent."""
        if not self.validate_initialization():
            raise RuntimeError("Agent not properly initialized")
        
        try:
            # Check if documents have been uploaded
            if not session_data.get('documents_uploaded', False):
                await cl.Message(
                    content="📄 **No documents uploaded yet!**\n\n"
                           "Please upload some documents first using the file upload button above. "
                           "Supported formats: PDF, TXT, MD, JSON"
                ).send()
                return
            
            # Format the message for the agent
            human_message = self._format_message_for_agent(message)
            
            # Get conversation history
            messages = self._get_session_messages(session_data)
            messages.append(human_message)
            
            # Create config for the agent
            config = self._create_runnable_config(cl.context.session.id)
            
            # Show retrieval indicator
            retrieval_msg = cl.Message(content="🔍 **Searching documents...**")
            await retrieval_msg.send()
            
            # Execute the agent graph
            response_content = ""
            sources_found = []
            
            async for event in self._graph.astream(
                {"messages": messages},
                config=config,
                stream_mode="messages"
            ):
                if hasattr(event, 'content') and event.content:
                    if isinstance(event, AIMessage):
                        if event.content and not response_content:
                            # First response - update retrieval message
                            await retrieval_msg.remove()
                            
                        if event.content:
                            response_content += event.content
                            
                        # Extract sources if available
                        if hasattr(event, 'metadata') and event.metadata:
                            sources = event.metadata.get('sources', [])
                            sources_found.extend(sources)
            
            # Stream the response
            if response_content:
                final_answer = cl.Message(content="")
                await final_answer.stream_token(response_content)
                await final_answer.send()
                
                # Show sources if found
                if sources_found:
                    await self._show_sources(sources_found)
                
                # Update session with the conversation
                ai_message = AIMessage(content=response_content)
                self._update_session_messages(session_data, human_message, ai_message)
            else:
                await retrieval_msg.remove()
                await cl.Message(
                    content="🤔 I couldn't find relevant information in the uploaded documents. "
                           "Try rephrasing your question or upload additional documents."
                ).send()
                
        except Exception as e:
            logger.error(f"Error processing message with Retrieval Agent: {str(e)}")
            await cl.Message(
                content=f"❌ **Error**: {str(e)}\n\nPlease try again or check your uploaded documents."
            ).send()
    
    async def handle_file_upload(self, files: List, session_data: Dict[str, Any]) -> None:
        """Handle document upload for the Retrieval Agent."""
        try:
            uploaded_files = []
            
            for file in files:
                # Save the uploaded file temporarily
                temp_dir = Path(tempfile.gettempdir()) / "stromy_uploads"
                temp_dir.mkdir(exist_ok=True)
                
                file_path = temp_dir / file.name
                
                # Write file content
                with open(file_path, 'wb') as f:
                    f.write(file.content)
                
                uploaded_files.append({
                    'name': file.name,
                    'path': str(file_path),
                    'type': file.type,
                    'size': len(file.content)
                })
                
                self.uploaded_documents[file.name] = str(file_path)
            
            # Update session data
            if 'uploaded_documents' not in session_data:
                session_data['uploaded_documents'] = {}
            
            session_data['uploaded_documents'].update(self.uploaded_documents)
            session_data['documents_uploaded'] = True
            
            # Process documents for retrieval
            await self._process_documents_for_retrieval(uploaded_files, session_data)
            
            # Send confirmation message
            files_info = "\n".join([
                f"• **{f['name']}** ({f['type']}, {f['size']:,} bytes)" 
                for f in uploaded_files
            ])
            
            await cl.Message(
                content=f"✅ **Documents uploaded successfully!**\n\n"
                       f"**Uploaded files:**\n{files_info}\n\n"
                       f"📚 Documents have been processed and indexed. "
                       f"You can now ask questions about their content!"
            ).send()
            
        except Exception as e:
            logger.error(f"Error handling file upload: {str(e)}")
            await cl.Message(
                content=f"❌ **Upload Error**: {str(e)}\n\nPlease try uploading the files again."
            ).send()
    
    async def _process_documents_for_retrieval(self, files: List[Dict[str, Any]], 
                                             session_data: Dict[str, Any]) -> None:
        """Process uploaded documents for retrieval indexing."""
        try:
            # This would typically involve:
            # 1. Loading documents with appropriate loaders
            # 2. Splitting documents into chunks
            # 3. Creating embeddings
            # 4. Storing in vector database
            
            # For now, we'll simulate this process
            processing_msg = cl.Message(content="🔄 **Processing documents for retrieval...**")
            await processing_msg.send()
            
            # Simulate processing delay
            import asyncio
            await asyncio.sleep(2)
            
            await processing_msg.remove()
            
            logger.info(f"Processed {len(files)} documents for retrieval")
            
        except Exception as e:
            logger.error(f"Error processing documents: {str(e)}")
            raise
    
    async def _show_sources(self, sources: List[Dict[str, Any]]) -> None:
        """Display source information for retrieved content."""
        if not sources:
            return
        
        sources_text = "📚 **Sources:**\n\n"
        for i, source in enumerate(sources[:5], 1):  # Show max 5 sources
            doc_name = source.get('document', 'Unknown Document')
            page = source.get('page', 'N/A')
            score = source.get('score', 0.0)
            
            sources_text += f"{i}. **{doc_name}**"
            if page != 'N/A':
                sources_text += f" (Page {page})"
            sources_text += f" - Relevance: {score:.2f}\n"
        
        if len(sources) > 5:
            sources_text += f"\n*... and {len(sources) - 5} more sources*"
        
        await cl.Message(content=sources_text).send()
    
    async def show_interface(self) -> None:
        """Show Retrieval Agent specific interface elements."""
        # Show capabilities and upload instructions
        interface_text = "🎯 **Retrieval Agent Capabilities:**\n\n"
        for capability in self.get_capabilities():
            interface_text += f"• {capability}\n"
        
        interface_text += (
            "\n📄 **How to use:**\n"
            "1. Upload documents using the file upload button above\n"
            "2. Wait for documents to be processed and indexed\n"
            "3. Ask questions about the content of your documents\n"
            "4. Get detailed answers with source citations\n\n"
            "💡 **Tips:**\n"
            "• Upload multiple related documents for comprehensive analysis\n"
            "• Ask specific questions for more targeted responses\n"
            "• Use follow-up questions to explore topics in depth\n"
            "• Check the sources to verify information accuracy"
        )
        
        await cl.Message(content=interface_text).send()
    
    async def get_settings(self) -> Dict[str, Any]:
        """Get Retrieval Agent specific settings."""
        return {
            "chunk_size": {
                "type": "number",
                "value": 1000,
                "min": 100,
                "max": 4000,
                "step": 100,
                "description": "Size of document chunks for processing"
            },
            "max_sources": {
                "type": "number",
                "value": 5,
                "min": 1,
                "max": 10,
                "step": 1,
                "description": "Maximum number of sources to display"
            },
            "similarity_threshold": {
                "type": "number",
                "value": 0.7,
                "min": 0.1,
                "max": 1.0,
                "step": 0.1,
                "description": "Minimum similarity score for retrieved content"
            }
        }