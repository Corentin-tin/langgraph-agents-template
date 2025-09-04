"""
Data Enrichment Agent wrapper for Chainlit integration.

This module provides a Chainlit-compatible wrapper for the Data Enrichment Agent,
which specializes in data processing, transformation, and enrichment tasks.
"""

import json
import logging
import tempfile
from pathlib import Path
from typing import Dict, Any, List

import chainlit as cl
from langchain_core.messages import HumanMessage, AIMessage

from stromy.chainlit_app.agent_wrappers.base import AgentWrapper

# Initialize logger
logger = logging.getLogger(__name__)


class DataEnrichmentAgentWrapper(AgentWrapper):
    """Chainlit wrapper for the Data Enrichment Agent."""
    
    def get_description(self) -> str:
        """Get a description of this agent's capabilities."""
        return (
            "A specialized agent for data processing, enrichment, and transformation. "
            "Upload data files to clean, validate, transform, and enhance your data "
            "with intelligent processing capabilities."
        )
    
    def get_capabilities(self) -> List[str]:
        """Get a list of this agent's capabilities."""
        return [
            "📊 Data processing and transformation",
            "✅ Data validation and cleaning",
            "🔄 Format conversion and enrichment",
            "📋 Structured data extraction",
            "🔍 Data quality assessment",
            "⚡ Automated data workflows"
        ]
    
    async def process_message(self, message: cl.Message, session_data: Dict[str, Any]) -> None:
        """Process an incoming message through the Data Enrichment Agent."""
        if not self.validate_initialization():
            raise RuntimeError("Agent not properly initialized")
        
        try:
            # Check if data files have been uploaded for certain operations
            if any(keyword in message.content.lower() for keyword in 
                   ['process', 'clean', 'transform', 'validate', 'analyze']) and \
               not session_data.get('data_uploaded', False):
                await cl.Message(
                    content="📊 **No data uploaded yet!**\n\n"
                           "For data processing tasks, please upload your data files first "
                           "(CSV, JSON, Excel, etc.) using the file upload button above.\n\n"
                           "Or ask me general questions about data processing!"
                ).send()
                return
            
            # Format the message for the agent
            human_message = self._format_message_for_agent(message)
            
            # Get conversation history
            messages = self._get_session_messages(session_data)
            messages.append(human_message)
            
            # Create config for the agent
            config = self._create_runnable_config(cl.context.session.id)
            
            # Show processing indicator
            processing_msg = cl.Message(content="🔄 **Processing data request...**")
            await processing_msg.send()
            
            # Execute the agent graph
            response_content = ""
            data_results = []
            
            async for event in self._graph.astream(
                {"messages": messages},
                config=config,
                stream_mode="messages"
            ):
                if hasattr(event, 'content') and event.content:
                    if isinstance(event, AIMessage):
                        if event.content and not response_content:
                            # First response - update processing message
                            await processing_msg.remove()
                            
                        if event.content:
                            response_content += event.content
                            
                        # Extract data processing results if available
                        if hasattr(event, 'metadata') and event.metadata:
                            results = event.metadata.get('data_results', [])
                            data_results.extend(results)
            
            # Send the response
            if response_content:
                await cl.Message(content=response_content).send()
                
                # Show data processing results if available
                if data_results:
                    await self._show_data_results(data_results)
                
                # Update session with the conversation
                ai_message = AIMessage(content=response_content)
                self._update_session_messages(session_data, human_message, ai_message)
            else:
                await processing_msg.remove()
                await cl.Message(
                    content="🤔 I couldn't process that data request. "
                           "Please try rephrasing or upload data files for analysis."
                ).send()
                
        except Exception as e:
            logger.error(f"Error processing message with Data Enrichment Agent: {str(e)}")
            await cl.Message(
                content=f"❌ **Error**: {str(e)}\n\nPlease try again or check your data format."
            ).send()
    
    async def handle_file_upload(self, files: List, session_data: Dict[str, Any]) -> None:
        """Handle data file upload for the Data Enrichment Agent."""
        try:
            uploaded_files = []
            processed_data = []
            
            for file in files:
                # Save the uploaded file temporarily
                temp_dir = Path(tempfile.gettempdir()) / "stromy_data"
                temp_dir.mkdir(exist_ok=True)
                
                file_path = temp_dir / file.name
                
                # Write file content
                with open(file_path, 'wb') as f:
                    f.write(file.content)
                
                # Analyze file format and basic properties
                file_info = await self._analyze_uploaded_file(file, file_path)
                uploaded_files.append(file_info)
                
                # Store file path for processing
                if 'uploaded_data_files' not in session_data:
                    session_data['uploaded_data_files'] = []
                
                session_data['uploaded_data_files'].append({
                    'name': file.name,
                    'path': str(file_path),
                    'type': file.type,
                    'info': file_info
                })
            
            # Update session data
            session_data['data_uploaded'] = True
            
            # Create file summary
            files_info = "\n".join([
                f"• **{f['name']}** ({f.get('format', 'Unknown')}) - {f.get('records', 'N/A')} records"
                for f in uploaded_files
            ])
            
            await cl.Message(
                content=f"✅ **Data files uploaded successfully!**\n\n"
                       f"**Uploaded files:**\n{files_info}\n\n"
                       f"🔄 **What you can do now:**\n"
                       f"• Ask me to analyze the data quality\n"
                       f"• Request data cleaning or validation\n"
                       f"• Convert between different formats\n"
                       f"• Extract specific insights from the data\n"
                       f"• Transform or enrich the data"
            ).send()
            
        except Exception as e:
            logger.error(f"Error handling file upload: {str(e)}")
            await cl.Message(
                content=f"❌ **Upload Error**: {str(e)}\n\nPlease try uploading the files again."
            ).send()
    
    async def _analyze_uploaded_file(self, file, file_path: Path) -> Dict[str, Any]:
        """Analyze an uploaded data file."""
        try:
            file_info = {
                'name': file.name,
                'size': len(file.content),
                'type': file.type
            }
            
            # Try to determine file format and basic properties
            if file.name.endswith('.csv'):
                file_info['format'] = 'CSV'
                # Could analyze CSV structure here
            elif file.name.endswith('.json'):
                file_info['format'] = 'JSON'
                try:
                    with open(file_path, 'r') as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            file_info['records'] = len(data)
                        elif isinstance(data, dict):
                            file_info['records'] = len(data.keys())
                except:
                    pass
            elif file.name.endswith(('.xlsx', '.xls')):
                file_info['format'] = 'Excel'
            else:
                file_info['format'] = 'Unknown'
            
            return file_info
            
        except Exception as e:
            logger.error(f"Error analyzing file {file.name}: {str(e)}")
            return {
                'name': file.name,
                'size': len(file.content),
                'type': file.type,
                'format': 'Unknown',
                'error': str(e)
            }
    
    async def _show_data_results(self, results: List[Dict[str, Any]]) -> None:
        """Display data processing results."""
        if not results:
            return
        
        results_text = "📊 **Data Processing Results:**\n\n"
        
        for i, result in enumerate(results[:5], 1):  # Show max 5 results
            operation = result.get('operation', 'Processing')
            status = result.get('status', 'unknown')
            details = result.get('details', '')
            
            status_emoji = "✅" if status == "success" else "⚠️" if status == "warning" else "❌"
            
            results_text += f"{i}. {status_emoji} **{operation}**\n"
            if details:
                results_text += f"   *Details*: {details}\n"
            results_text += "\n"
        
        if len(results) > 5:
            results_text += f"\n*... and {len(results) - 5} more results*"
        
        await cl.Message(content=results_text).send()
    
    async def show_interface(self) -> None:
        """Show Data Enrichment Agent specific interface elements."""
        # Show capabilities and usage instructions
        interface_text = "🎯 **Data Enrichment Agent Capabilities:**\n\n"
        for capability in self.get_capabilities():
            interface_text += f"• {capability}\n"
        
        interface_text += (
            "\n📊 **How to use:**\n"
            "1. Upload data files (CSV, JSON, Excel) using the file upload button\n"
            "2. Ask me to analyze, clean, or transform your data\n"
            "3. Request specific data operations or insights\n"
            "4. Download processed results when available\n\n"
            "💡 **Example requests:**\n"
            "• 'Analyze the data quality of my uploaded file'\n"
            "• 'Clean and validate the customer data'\n"
            "• 'Convert this CSV to JSON format'\n"
            "• 'Extract unique values from the name column'\n"
            "• 'Find and fix any data inconsistencies'"
        )
        
        await cl.Message(content=interface_text).send()
    
    async def get_settings(self) -> Dict[str, Any]:
        """Get Data Enrichment Agent specific settings."""
        return {
            "auto_detect_format": {
                "type": "boolean",
                "value": True,
                "description": "Automatically detect data file formats"
            },
            "validation_level": {
                "type": "select",
                "value": "medium",
                "options": ["basic", "medium", "strict"],
                "description": "Data validation strictness level"
            },
            "max_file_size": {
                "type": "number",
                "value": 10,
                "min": 1,
                "max": 100,
                "step": 1,
                "description": "Maximum file size in MB"
            },
            "show_processing_steps": {
                "type": "boolean",
                "value": True,
                "description": "Show detailed processing steps"
            }
        }