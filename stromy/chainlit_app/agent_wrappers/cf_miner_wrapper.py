"""
CF Miner Agent wrapper for Chainlit integration.

This module provides a Chainlit-compatible wrapper for the CF Miner Agent,
which specializes in context-free document mining and analysis.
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


class CFMinerWrapper(AgentWrapper):
    """Chainlit wrapper for the CF Miner Agent."""
    
    def get_description(self) -> str:
        """Get a description of this agent's capabilities."""
        return (
            "A specialized document mining agent for context-free text analysis. "
            "Upload documents to extract patterns, identify key information, "
            "and mine structured insights without requiring specific context."
        )
    
    def get_capabilities(self) -> List[str]:
        """Get a list of this agent's capabilities."""
        return [
            "📄 Document analysis and mining",
            "🔍 Context-free text extraction",
            "🎯 Pattern recognition in documents",
            "📊 Structured information extraction",
            "🏷️ Entity and keyword identification",
            "📈 Document insights and summaries"
        ]
    
    async def process_message(self, message: cl.Message, session_data: Dict[str, Any]) -> None:
        """Process an incoming message through the CF Miner Agent."""
        if not self.validate_initialization():
            raise RuntimeError("Agent not properly initialized")
        
        try:
            # Check if documents have been uploaded for mining operations
            if any(keyword in message.content.lower() for keyword in 
                   ['mine', 'extract', 'analyze', 'find patterns', 'document']) and \
               not session_data.get('documents_uploaded', False):
                await cl.Message(
                    content="📄 **No documents uploaded yet!**\n\n"
                           "For document mining tasks, please upload your documents first "
                           "(PDF, TXT, MD, etc.) using the file upload button above.\n\n"
                           "Or ask me general questions about document mining!"
                ).send()
                return
            
            # Format the message for the agent
            human_message = self._format_message_for_agent(message)
            
            # Get conversation history
            messages = self._get_session_messages(session_data)
            messages.append(human_message)
            
            # Create config for the agent
            config = self._create_runnable_config(cl.context.session.id)
            
            # Show mining indicator
            mining_msg = cl.Message(content="⛏️ **Mining documents...**")
            await mining_msg.send()
            
            # Execute the agent graph
            response_content = ""
            mining_results = []
            
            async for event in self._graph.astream(
                {"messages": messages},
                config=config,
                stream_mode="messages"
            ):
                if hasattr(event, 'content') and event.content:
                    if isinstance(event, AIMessage):
                        if event.content and not response_content:
                            # First response - update mining message
                            await mining_msg.remove()
                            
                        if event.content:
                            response_content += event.content
                            
                        # Extract mining results if available
                        if hasattr(event, 'metadata') and event.metadata:
                            results = event.metadata.get('mining_results', [])
                            mining_results.extend(results)
            
            # Send the response
            if response_content:
                await cl.Message(content=response_content).send()
                
                # Show mining results if available
                if mining_results:
                    await self._show_mining_results(mining_results)
                
                # Update session with the conversation
                ai_message = AIMessage(content=response_content)
                self._update_session_messages(session_data, human_message, ai_message)
            else:
                await mining_msg.remove()
                await cl.Message(
                    content="🤔 I couldn't find relevant patterns in the documents. "
                           "Try asking for specific information or upload different documents."
                ).send()
                
        except Exception as e:
            logger.error(f"Error processing message with CF Miner: {str(e)}")
            await cl.Message(
                content=f"❌ **Error**: {str(e)}\n\nPlease try again or check your documents."
            ).send()
    
    async def handle_file_upload(self, files: List, session_data: Dict[str, Any]) -> None:
        """Handle document upload for the CF Miner Agent."""
        try:
            uploaded_files = []
            
            for file in files:
                # Save the uploaded file temporarily
                temp_dir = Path(tempfile.gettempdir()) / "stromy_mining"
                temp_dir.mkdir(exist_ok=True)
                
                file_path = temp_dir / file.name
                
                # Write file content
                with open(file_path, 'wb') as f:
                    f.write(file.content)
                
                # Analyze file for mining suitability
                file_info = await self._analyze_document(file, file_path)
                uploaded_files.append(file_info)
                
                # Store file path for mining
                if 'mining_documents' not in session_data:
                    session_data['mining_documents'] = []
                
                session_data['mining_documents'].append({
                    'name': file.name,
                    'path': str(file_path),
                    'type': file.type,
                    'info': file_info
                })
            
            # Update session data
            session_data['documents_uploaded'] = True
            
            # Process documents for mining readiness
            await self._prepare_documents_for_mining(uploaded_files, session_data)
            
            # Create file summary
            files_info = "\n".join([
                f"• **{f['name']}** ({f.get('type', 'Unknown')}) - {f.get('pages', 'N/A')} pages, {f.get('text_length', 0):,} characters"
                for f in uploaded_files
            ])
            
            await cl.Message(
                content=f"✅ **Documents uploaded successfully!**\n\n"
                       f"**Uploaded documents:**\n{files_info}\n\n"
                       f"⛏️ **Ready for mining! You can now:**\n"
                       f"• Ask me to extract key information\n"
                       f"• Find patterns and trends in the text\n"
                       f"• Identify important entities and concepts\n"
                       f"• Generate document summaries\n"
                       f"• Mine specific data points or insights"
            ).send()
            
        except Exception as e:
            logger.error(f"Error handling document upload: {str(e)}")
            await cl.Message(
                content=f"❌ **Upload Error**: {str(e)}\n\nPlease try uploading the documents again."
            ).send()
    
    async def _analyze_document(self, file, file_path: Path) -> Dict[str, Any]:
        """Analyze a document for mining capabilities."""
        try:
            file_info = {
                'name': file.name,
                'size': len(file.content),
                'type': file.type
            }
            
            # Basic document analysis
            if file.name.endswith('.txt'):
                file_info['format'] = 'Plain Text'
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    file_info['text_length'] = len(content)
                    file_info['pages'] = max(1, len(content) // 3000)  # Estimate pages
                    
            elif file.name.endswith('.pdf'):
                file_info['format'] = 'PDF'
                # Would use PDF processing here
                file_info['pages'] = 'Unknown'
                file_info['text_length'] = 'Unknown'
                
            elif file.name.endswith('.md'):
                file_info['format'] = 'Markdown'
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    file_info['text_length'] = len(content)
                    file_info['pages'] = max(1, len(content) // 3000)
                    
            else:
                file_info['format'] = 'Unknown'
                file_info['pages'] = 'N/A'
                file_info['text_length'] = 0
            
            return file_info
            
        except Exception as e:
            logger.error(f"Error analyzing document {file.name}: {str(e)}")
            return {
                'name': file.name,
                'size': len(file.content),
                'type': file.type,
                'format': 'Error',
                'error': str(e)
            }
    
    async def _prepare_documents_for_mining(self, files: List[Dict[str, Any]], 
                                          session_data: Dict[str, Any]) -> None:
        """Prepare documents for mining operations."""
        try:
            # Show preparation message
            prep_msg = cl.Message(content="🔄 **Preparing documents for mining...**")
            await prep_msg.send()
            
            # Simulate document preparation
            import asyncio
            await asyncio.sleep(1.5)
            
            await prep_msg.remove()
            
            logger.info(f"Prepared {len(files)} documents for mining")
            
        except Exception as e:
            logger.error(f"Error preparing documents for mining: {str(e)}")
            raise
    
    async def _show_mining_results(self, results: List[Dict[str, Any]]) -> None:
        """Display mining results."""
        if not results:
            return
        
        results_text = "⛏️ **Mining Results:**\n\n"
        
        for i, result in enumerate(results[:5], 1):  # Show max 5 results
            result_type = result.get('type', 'Pattern')
            content = result.get('content', '')
            confidence = result.get('confidence', 0.0)
            source = result.get('source', 'Unknown')
            
            confidence_emoji = "🟢" if confidence > 0.8 else "🟡" if confidence > 0.5 else "🔴"
            
            results_text += f"{i}. {confidence_emoji} **{result_type}**\n"
            results_text += f"   *Content*: {content}\n"
            results_text += f"   *Source*: {source}\n"
            results_text += f"   *Confidence*: {confidence:.2f}\n\n"
        
        if len(results) > 5:
            results_text += f"\n*... and {len(results) - 5} more results*"
        
        await cl.Message(content=results_text).send()
    
    async def show_interface(self) -> None:
        """Show CF Miner specific interface elements."""
        # Show capabilities and usage instructions
        interface_text = "🎯 **CF Miner Capabilities:**\n\n"
        for capability in self.get_capabilities():
            interface_text += f"• {capability}\n"
        
        interface_text += (
            "\n⛏️ **How to use:**\n"
            "1. Upload documents (PDF, TXT, MD) using the file upload button\n"
            "2. Wait for documents to be prepared for mining\n"
            "3. Ask me to extract specific information or patterns\n"
            "4. Get structured insights and analysis results\n\n"
            "💡 **Example mining requests:**\n"
            "• 'Extract all dates and names from the documents'\n"
            "• 'Find key themes and concepts'\n"
            "• 'Identify important numbers and statistics'\n"
            "• 'Generate a summary of main points'\n"
            "• 'Look for patterns in the text structure'"
        )
        
        await cl.Message(content=interface_text).send()
    
    async def get_settings(self) -> Dict[str, Any]:
        """Get CF Miner specific settings."""
        return {
            "mining_depth": {
                "type": "select",
                "value": "medium",
                "options": ["shallow", "medium", "deep"],
                "description": "Depth of pattern analysis"
            },
            "confidence_threshold": {
                "type": "number",
                "value": 0.6,
                "min": 0.1,
                "max": 1.0,
                "step": 0.1,
                "description": "Minimum confidence for results"
            },
            "max_results": {
                "type": "number",
                "value": 10,
                "min": 5,
                "max": 50,
                "step": 5,
                "description": "Maximum number of results to show"
            },
            "include_low_confidence": {
                "type": "boolean",
                "value": False,
                "description": "Include low confidence results"
            }
        }