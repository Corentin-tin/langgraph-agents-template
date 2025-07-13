import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any
from .state import CFMinerState
from stromy.utils.file_operations import list_files_by_extension
from stromy.utils.prompt_loader import load_prompts_from_folder
from stromy.utils.document_loading import load_document_with_metadata
from stromy.utils.database_operations import extract_state_to_csv
from langchain import chat_models

logger = logging.getLogger(__name__)


def initialize_files_list(state: CFMinerState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Initialize the list of files to process based on configuration."""
    configuration = config.get("configurable", {})
    folder_path = configuration.get("folder_path", "./")
    recursive = configuration.get("recursive", False)
    file_extensions = configuration.get("file_extensions")
    
    try:
        filenames = list_files_by_extension(folder_path, file_extensions, recursive)
        logger.info(f"Successfully found {len(filenames)} files in {folder_path} (recursive={recursive})")
        return {"filenames": filenames}
    except Exception as e:
        logger.error(f"Failed to list files in {folder_path}: {str(e)}")
        return {"errors": [("file_listing", f"Failed to list files: {str(e)}")]}

def initialize_prompt_template(state: CFMinerState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Initialize prompts by loading them from the specified folder."""
    configuration = config.get("configurable", {})
    prompt_folder = configuration.get("prompt_folder")
    
    if not prompt_folder:
        logger.error("No prompt_folder specified in configuration")
        return {"errors": [("configuration", "prompt_folder not specified")]}
    
    try:
        prompts = load_prompts_from_folder(prompt_folder)
        logger.info(f"Successfully loaded {len(prompts)} prompts from {prompt_folder}")
        return {"prompts": prompts}
    except Exception as e:
        logger.error(f"Failed to load prompts from {prompt_folder}: {str(e)}")
        return {"errors": [("prompt_loading", f"Failed to load prompts: {str(e)}")]}


def extract_from_documents(state: CFMinerState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Extract structured data from documents using prompts and LLMs."""
    configuration = config.get("configurable", {})
    model_name = configuration.get("model", "gpt-4o-mini")
    temperature = configuration.get("model_temperature", 0)
    max_workers = configuration.get("max_workers", 1)
    
    if not state.filenames:
        logger.warning("No filenames found in state")
        return {"extracts": {}}
    
    if not state.prompts:
        logger.warning("No prompts found in state")
        return {"extracts": {}}
    
    try:
        # Initialize the model
        model = chat_models.init_chat_model(f"openai:{model_name}", temperature=temperature)
        logger.info(f"Initialized model: {model_name} with temperature {temperature}")
        
        if max_workers == 1:
            logger.info(f"Processing {len(state.filenames)} files with {len(state.prompts)} prompts sequentially")
            # Sequential processing using the same function as parallel processing
            extracts = {}
            
            # Process each file
            for filename in state.filenames:
                logger.info(f"Processing file: {filename}")
                file_extracts = {}
                
                # Process each prompt using the same function as parallel processing
                for prompt_name, prompt in state.prompts.items():
                    _, _, result, error = process_single_file_prompt(
                        model, filename, prompt_name, prompt
                    )
                    
                    if error:
                        file_extracts[prompt_name] = None
                        logger.error(f"Failed to process prompt '{prompt_name}' for file '{filename}': {error}")
                    else:
                        file_extracts[prompt_name] = result
                        logger.debug(f"Successfully extracted data for prompt '{prompt_name}' from file '{filename}'")
                
                extracts[filename] = file_extracts
        else:
            # Parallel processing
            logger.info(f"Processing {len(state.filenames)} files with {len(state.prompts)} prompts using {max_workers} parallel workers")
            
            extracts = {}
            
            # Create a list of all file-prompt combinations for parallel processing
            tasks = []
            for filename in state.filenames:
                for prompt_name, prompt in state.prompts.items():
                    tasks.append((model, filename, prompt_name, prompt))
            
            logger.info(f"Created {len(tasks)} tasks for parallel processing")
            
            # Process tasks in parallel using ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # Submit all tasks
                future_to_task = {
                    executor.submit(process_single_file_prompt, *task): task 
                    for task in tasks
                }
                
                # Collect results as they complete
                for future in as_completed(future_to_task):
                    filename, prompt_name, result, error = future.result()
                    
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
        
        logger.info(f"Successfully processed {len(extracts)} files with {len(state.prompts)} prompts each")
        return {"extracts": extracts}
        
    except Exception as e:
        logger.error(f"Failed to initialize model or process documents: {str(e)}")
        return {"errors": [("extraction", f"Failed to extract from documents: {str(e)}")]}


def process_single_file_prompt(model, filename, prompt_name, prompt):
    """Process a single file with a single prompt - designed for parallel execution."""
    logger.debug(f"Processing file '{filename}' with prompt '{prompt_name}'")
    
    try:
        # Load document with metadata
        document = load_document_with_metadata(filename)
        
        # Create structured output model
        structured_model = model.with_structured_output(prompt.response_format)
        
        # Build template variables dynamically based on prompt keys
        template_vars = {}
        
        # Handle page_content separately (always from document content)
        if "page_content" in prompt.keys:
            template_vars["page_content"] = document.page_content
        
        # Handle other variables with 3-tier fallback system
        for key in prompt.keys:
            if key != "page_content":  # Skip page_content as it's handled above
                # 1. First try document metadata
                if key in document.metadata and document.metadata[key]:
                    template_vars[key] = document.metadata[key]
                # 2. Fall back to prompt variables from prompts_variables.json
                elif key in prompt.prompt_variables:
                    template_vars[key] = prompt.prompt_variables[key]
                    logger.debug(f"Using prompt variable for '{key}': {prompt.prompt_variables[key]}")
                # 3. Final fallback to empty string
                else:
                    template_vars[key] = ""
                    logger.debug(f"No value found for template variable '{key}', using empty string")
        
        # Format the prompt with the dynamically built variables
        formatted_messages = prompt.prompt_template.format_messages(**template_vars)
        
        # Call the model with structured output
        result = structured_model.invoke(formatted_messages)
        
        logger.debug(f"Successfully processed file '{filename}' with prompt '{prompt_name}'")
        return (filename, prompt_name, result, None)
        
    except Exception as e:
        logger.error(f"Failed to process file '{filename}' with prompt '{prompt_name}': {str(e)}")
        return (filename, prompt_name, None, str(e))


def extract_to_database(state: CFMinerState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Extract data from the state and save as both direct and normalized CSV files."""
    configuration = config.get("configurable", {})
    output_folder_path = configuration.get("output_folder_path", "./db")
    key_name = configuration.get("key_name", "extracts")
    enable_normalization = configuration.get("enable_normalization", True)
    
    # Use the enhanced utility function to extract data to both direct and normalized CSVs
    direct_files_created, normalized_files_created, prompts_processed, error_message = extract_state_to_csv(
        state=state,
        key_name=key_name,
        output_folder_path=output_folder_path,
        add_source_filename=True,
        enable_normalization=enable_normalization
    )
    
    if error_message:
        logger.error(f"Database extraction failed: {error_message}")
        return {"errors": [("database_extraction", error_message)]}
    
    result = {
        "database_extracts": {
            "direct_files_created": direct_files_created,
            "normalized_files_created": normalized_files_created,
            "total_files_created": direct_files_created + normalized_files_created,
            "prompts_processed": prompts_processed,
            "output_folder": output_folder_path,
            "normalization_enabled": enable_normalization
        }
    }
    
    logger.info(f"Successfully created {direct_files_created} direct and {normalized_files_created} normalized CSV files in {output_folder_path}")
    return result


