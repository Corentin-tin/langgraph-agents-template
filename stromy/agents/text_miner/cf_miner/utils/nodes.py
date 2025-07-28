"""
Agent-specific node functions for CF Miner.

This module imports shared node functions and contains CF Miner-specific processing logic
following LangGraph best practices for type safety and node function signatures.
"""

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, Tuple, List, Optional, Union
from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import RunnableConfig

from .state import CFMinerState, CFMinerConfiguration
from stromy.agents.shared.nodes import (
    initialize_files_list,
    initialize_prompt_template,
    extract_to_database
)
from stromy.utils.document_loading import load_document_with_metadata
from stromy.utils.prompt_loader import Prompt
from langchain import chat_models

logger = logging.getLogger(__name__)


def process_single_file_prompt(
    model: BaseChatModel, 
    filename: str, 
    prompt_name: str, 
    prompt: Prompt
) -> Tuple[str, str, Optional[Any], Optional[str], List[str]]:
    """Process a single file with a single prompt - designed for parallel execution."""
    logger.debug(f"Processing file '{filename}' with prompt '{prompt_name}'")
    
    try:
        # Load document with metadata
        document = load_document_with_metadata(filename)
        
        # Create structured output model
        structured_model = model.with_structured_output(prompt.response_format)
        
        # Build template variables dynamically based on prompt keys
        template_vars = {}
        missing_variables = []
        
        # Handle page_content separately (always from document content)
        if "page_content" in prompt.keys:
            template_vars["page_content"] = document.page_content
        
        # Handle other variables with 3-tier fallback system
        for key in prompt.keys:
            if key != "page_content":  # Skip page_content as it's handled above
                # 1. First try document metadata
                if key in document.metadata and document.metadata[key]:
                    template_vars[key] = document.metadata[key]
                # 2. Fall back to template variables from config.yaml
                elif key in prompt.prompt_variables:
                    template_vars[key] = prompt.prompt_variables[key]
                    logger.debug(f"Using template variable for '{key}': {prompt.prompt_variables[key]}")
                # 3. Final fallback to empty string
                else:
                    template_vars[key] = ""
                    missing_variables.append(key)
                    logger.warning(f"Template variable '{key}' not found in document metadata or template variables for file '{filename}' with prompt '{prompt_name}', using empty string")
        
        # Log a summary warning if any variables were missing
        if missing_variables:
            logger.warning(f"Prompt template not fully filled for file '{filename}' with prompt '{prompt_name}': missing variables {missing_variables}")
        
        # Format the prompt with the dynamically built variables
        formatted_messages = prompt.prompt_template.format_messages(**template_vars)

        # Log the formatted messages for debugging
        logger.debug(f"Formatted messages for prompt '{prompt_name}': {formatted_messages}")
        
        # Call the model with structured output
        result = structured_model.invoke(formatted_messages)
        
        logger.debug(f"Successfully processed file '{filename}' with prompt '{prompt_name}'")
        return (filename, prompt_name, result, None, missing_variables)
        
    except Exception as e:
        logger.error(f"Failed to process file '{filename}' with prompt '{prompt_name}': {str(e)}")
        return (filename, prompt_name, None, str(e), [])


def extract_from_documents(state: CFMinerState, config: RunnableConfig) -> Dict[str, Any]:
    """Extract structured data from documents using prompts and LLMs."""
    configuration = config.get("configurable", {})
    model_name = configuration.get("model", "gpt-4o-mini")
    temperature = configuration.get("model_temperature", 0)
    max_workers = configuration.get("max_workers", 1)
    
    filenames = state.get("filenames", [])
    if not filenames:
        logger.warning("No filenames found in state")
        return {"extracts": {}}
    
    prompts = state.get("prompts", {})
    if not prompts:
        logger.warning("No prompts found in state")
        return {"extracts": {}}
    
    try:
        # Initialize the model
        logger.info(f"Initializing model: {model_name} (temperature={temperature})")
        model = chat_models.init_chat_model(f"openai:{model_name}", temperature=temperature)
        logger.debug(f"Model initialized successfully: {model_name}")
        
        if max_workers == 1:
            logger.info(f"Starting sequential processing: {len(filenames)} files with {len(prompts)} prompts")
            # Sequential processing using the same function as parallel processing
            extracts = {}
            template_errors = []
            
            # Process each file
            for filename in filenames:
                logger.info(f"Processing file: {filename}")
                file_extracts = {}
                
                # Process each prompt using the same function as parallel processing
                for prompt_name, prompt in prompts.items():
                    _, _, result, error, missing_variables = process_single_file_prompt(
                        model, filename, prompt_name, prompt
                    )
                    
                    if error:
                        file_extracts[prompt_name] = None
                        logger.error(f"Failed to process prompt '{prompt_name}' for file '{filename}': {error}")
                    else:
                        file_extracts[prompt_name] = result
                        logger.debug(f"Successfully extracted data for prompt '{prompt_name}' from file '{filename}'")
                    
                    # Collect template variable warnings
                    if missing_variables:
                        template_errors.append((
                            "template_variables",
                            f"Missing template variables in file '{filename}' with prompt '{prompt_name}': {missing_variables}"
                        ))
                
                extracts[filename] = file_extracts
        else:
            # Parallel processing
            logger.info(f"Starting parallel processing: {len(filenames)} files with {len(prompts)} prompts using {max_workers} workers")
            
            extracts = {}
            template_errors = []
            
            # Create a list of all file-prompt combinations for parallel processing
            tasks = []
            for filename in filenames:
                for prompt_name, prompt in prompts.items():
                    tasks.append((model, filename, prompt_name, prompt))
            
            logger.debug(f"Created {len(tasks)} tasks for parallel execution")
            
            # Process tasks in parallel using ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # Submit all tasks
                future_to_task = {
                    executor.submit(process_single_file_prompt, *task): task 
                    for task in tasks
                }
                
                # Collect results as they complete
                for future in as_completed(future_to_task):
                    filename, prompt_name, result, error, missing_variables = future.result()
                    
                    # Initialize file extracts if not exists
                    if filename not in extracts:
                        extracts[filename] = {}
                    
                    # Store result or error
                    if error:
                        extracts[filename][prompt_name] = None
                        logger.error(f"Task failed for file '{filename}' with prompt '{prompt_name}': {error}")
                    else:
                        extracts[filename][prompt_name] = result
                        logger.debug(f"Task completed successfully for file '{filename}' with prompt '{prompt_name}'")
                    
                    # Collect template variable warnings
                    if missing_variables:
                        template_errors.append((
                            "template_variables",
                            f"Missing template variables in file '{filename}' with prompt '{prompt_name}': {missing_variables}"
                        ))
        
        success_count = sum(1 for file_extracts in extracts.values() for result in file_extracts.values() if result is not None)
        total_expected = len(extracts) * len(prompts)
        logger.info(f"Document processing completed: {success_count}/{total_expected} successful extractions from {len(extracts)} files")
        
        # Build return dict with extracts and any template errors
        result_dict = {"extracts": extracts}
        if template_errors:
            result_dict["errors"] = template_errors
            logger.info(f"Template variable warnings: {len(template_errors)} issues found")
        
        return result_dict
        
    except Exception as e:
        logger.error(f"Document processing failed: {str(e)}")
        return {"errors": [("extraction", f"Failed to extract from documents: {str(e)}")]}