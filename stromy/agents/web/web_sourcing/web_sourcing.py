"""
LangGraph agent for web sourcing and search query generation.

This agent takes a user query, generates 10 diverse search variations using AI,
and executes web searches using Tavily Search to retrieve comprehensive results.
"""

import logging
from typing import Any, Dict, List, Optional
from langgraph.graph import StateGraph, END

from .utils.state import (
    WebSourcingState as State,
    WebSourcingConfiguration as Configuration,
)
from .utils.nodes import (
    initialize_user_query,
    generate_search_queries,
    execute_searches,
    select_urls_for_processing,
    convert_urls_to_markdown,
    compile_results,
)

# Initialize logger
logger = logging.getLogger(__name__)

web_sourcing = (
    StateGraph(State, config_schema=Configuration)
    .add_node("initialize_user_query", initialize_user_query)
    .add_node("generate_search_queries", generate_search_queries)
    .add_node("execute_searches", execute_searches)
    .add_node("select_urls_for_processing", select_urls_for_processing)
    .add_node("convert_urls_to_markdown", convert_urls_to_markdown)
    .add_node("compile_results", compile_results)
    .add_edge("__start__", "initialize_user_query")
    .add_edge("initialize_user_query", "generate_search_queries")
    .add_edge("generate_search_queries", "execute_searches")
    .add_edge("execute_searches", "select_urls_for_processing")
    .add_edge("select_urls_for_processing", "convert_urls_to_markdown")
    .add_edge("convert_urls_to_markdown", "compile_results")
    .add_edge("compile_results", END)
    .compile(name="Enhanced Web Sourcing Agent")
)


def invoke_graph(
    user_query: str,
    prompt_folder: str,
    model: str = "gpt-4o-mini",
    model_temperature: float = 0.7,
    num_search_queries: int = 10,
    max_results_per_query: int = 20,
    max_urls_to_process: int = 10,
    url_selection_strategy: str = "top_n",
    output_directory: str = "./markdown_output",
    max_conversion_workers: int = 3,
    tavily_api_key: Optional[str] = None,
    search_country: Optional[str] = None,
    query_languages: Optional[List[str]] = None,
    multilingual_queries: bool = False,
    **kwargs
) -> Dict[str, Any]:
    """
    Function to invoke the enhanced web sourcing graph with specified parameters.
    
    Args:
        user_query (str): The user query to generate search variations for
        prompt_folder (str): Path to folder containing search query generation prompts
        model (str): Model to use for search query generation (default: "gpt-4o-mini")
        model_temperature (float): Temperature for the LLM (0-1, default: 0.7)
        num_search_queries (int): Number of search queries to generate (default: 10, range: 1-20)
        max_results_per_query (int): Number of search results per query (default: 20)
        max_urls_to_process (int): Maximum URLs to convert to markdown (default: 10)
        url_selection_strategy (str): URL selection strategy: "top_n", "threshold", "diversity" (default: "top_n")
        output_directory (str): Directory to save markdown files (default: "./markdown_output")
        max_conversion_workers (int): Parallel workers for URL conversion (default: 3)
        tavily_api_key (Optional[str]): Tavily API key (uses environment variable if not provided)
        search_country (Optional[str]): Country for regional search (e.g., "netherlands", None for global)
        query_languages (Optional[List[str]]): Languages for query generation (default: ["english"])
        multilingual_queries (bool): Generate queries in multiple languages (default: False)
        **kwargs: Additional configuration parameters
        
    Returns:
        Dictionary containing:
            - user_query: Original user query
            - search_queries: List of 10 generated search queries
            - search_results: Dict mapping queries to their search results
            - selected_urls: List of selected URLs with metadata
            - markdown_files: List of paths to generated markdown files
            - url_processing_results: Results from URL-to-markdown conversion
            - compiled_results: Comprehensive structured results
    """
    # Set default values for new parameters
    if query_languages is None:
        query_languages = ["english"]
        
    config = {
        "configurable": {
            "user_query": user_query,
            "prompt_folder": prompt_folder,
            "model": model,
            "model_temperature": model_temperature,
            "num_search_queries": num_search_queries,
            "max_results_per_query": max_results_per_query,
            "max_urls_to_process": max_urls_to_process,
            "url_selection_strategy": url_selection_strategy,
            "output_directory": output_directory,
            "max_conversion_workers": max_conversion_workers,
            "tavily_api_key": tavily_api_key,
            "search_country": search_country,
            "query_languages": query_languages,
            "multilingual_queries": multilingual_queries,
            **kwargs
        }
    }
    
    logger.info(f"Invoking web sourcing graph for query: {user_query}")
    
    try:
        result = web_sourcing.invoke({}, config)
        
        # Log summary if available
        if "compiled_results" in result and "summary" in result["compiled_results"]:
            summary = result["compiled_results"]["summary"]
            logger.info(f"Web sourcing completed: {summary['total_results']} results from {summary['successful_queries']}/{summary['total_queries']} queries")
        
        return result
        
    except Exception as e:
        error_msg = f"Web sourcing graph failed: {str(e)}"
        logger.error(error_msg)
        return {
            "errors": [("graph_execution", error_msg)],
            "user_query": user_query,
            "search_queries": [],
            "search_results": {},
            "compiled_results": {}
        }

# Convenience functions for different search use cases

def invoke_web_sourcing_for_project(
    user_query: str,
    project_name: str,
    base_folder: str = "workspaces/projects",
    prompt_folder: Optional[str] = None,
    num_search_queries: int = 10,
    max_results_per_query: int = 8,
    max_urls_to_process: int = 5,
    search_country: Optional[str] = None,
    query_languages: Optional[List[str]] = None,
    multilingual_queries: bool = False,
    create_project_if_missing: bool = True,
    **kwargs
) -> Dict[str, Any]:
    """
    Project-integrated web sourcing with comprehensive process logging.
    
    This function integrates web sourcing into the project workflow with:
    - Automatic project creation if needed
    - Standardized folder structure with web_sources directory
    - Comprehensive process transparency logging
    - Document storage in project structure
    
    Args:
        user_query (str): The search query to research
        project_name (str): Name of the project to integrate with
        base_folder (str): Base folder for projects (default: "workspaces/projects")
        prompt_folder (Optional[str]): Path to prompts (defaults to project search prompts)
        num_search_queries (int): Number of search queries to generate (default: 10)
        max_results_per_query (int): Results per query (default: 8)
        max_urls_to_process (int): Maximum URLs to process (default: 5)
        search_country (Optional[str]): Country for regional search
        query_languages (Optional[List[str]]): Languages for queries
        multilingual_queries (bool): Enable multilingual query generation
        create_project_if_missing (bool): Create project if it doesn't exist
        **kwargs: Additional parameters for web sourcing
        
    Returns:
        Dictionary containing:
            - All standard web sourcing results
            - project_info: Information about project integration
            - process_logs: Paths to generated log files
            - session_summary: Summary for immediate use
    """
    import time
    from pathlib import Path
    from ..utils.process_logger import WebSourcingProcessLogger
    from ....init.project_creator import create_project_structure
    
    start_time = time.time()
    
    # Setup project paths
    project_path = Path(base_folder) / project_name
    created_new_project = False
    
    # Create project if missing and requested
    if not project_path.exists() and create_project_if_missing:
        logger.info(f"Creating new project: {project_name}")
        create_project_structure(
            base_folder=base_folder,
            tree_name=project_name,
            number_of_prompts=1,
            project_type="issue_analysis"  # Default for web sourcing projects
        )
        created_new_project = True
        logger.info(f"Created project structure at: {project_path}")
    elif not project_path.exists():
        raise ValueError(f"Project '{project_name}' does not exist at {project_path}. Set create_project_if_missing=True to auto-create.")
    
    # Set default prompt folder if not provided
    if prompt_folder is None:
        # Look for search-related prompts in project
        project_prompts = project_path / "prompts"
        if project_prompts.exists():
            # Use first available prompt folder
            prompt_dirs = [d for d in project_prompts.iterdir() if d.is_dir()]
            if prompt_dirs:
                prompt_folder = str(prompt_dirs[0])
                logger.info(f"Using project prompt folder: {prompt_folder}")
            else:
                raise ValueError(f"No prompt folders found in project at {project_prompts}")
        else:
            raise ValueError(f"No prompts directory found in project at {project_prompts}")
    
    # Initialize process logger
    process_logger = WebSourcingProcessLogger(
        project_path=str(project_path),
        user_query=user_query
    )
    
    # Log project information
    process_logger.log_project_info(
        project_name=project_name,
        project_path=str(project_path),
        created_new=created_new_project
    )
    
    # Log parameters
    parameters = {
        "num_search_queries": num_search_queries,
        "max_results_per_query": max_results_per_query,
        "max_urls_to_process": max_urls_to_process,
        "search_country": search_country,
        "query_languages": query_languages or ["english"],
        "multilingual_queries": multilingual_queries,
        "prompt_folder": prompt_folder,
        **kwargs
    }
    process_logger.log_parameters(parameters)
    
    # Set output directory to project web_sources/documents
    output_directory = str(project_path / "web_sources" / "documents")
    
    try:
        # Execute web sourcing
        logger.info(f"Starting web sourcing for project '{project_name}' with query: {user_query}")
        
        result = invoke_graph(
            user_query=user_query,
            prompt_folder=prompt_folder,
            num_search_queries=num_search_queries,
            max_results_per_query=max_results_per_query,
            max_urls_to_process=max_urls_to_process,
            output_directory=output_directory,
            search_country=search_country,
            query_languages=query_languages,
            multilingual_queries=multilingual_queries,
            project_name=project_name,
            project_path=str(project_path),
            **kwargs
        )
        
        # Log query generation results
        if "search_queries" in result:
            language_config = {
                "query_languages": query_languages or ["english"],
                "multilingual_queries": multilingual_queries,
                "search_country": search_country
            }
            process_logger.log_query_generation(
                language_config=language_config,
                generated_queries=result["search_queries"]
            )
        
        # Log search results and selection
        if "search_results" in result and "selected_urls" in result:
            selection_strategy = parameters.get("url_selection_strategy", "top_n")
            process_logger.log_search_results(
                search_results=result["search_results"],
                selected_urls=result["selected_urls"],
                selection_strategy=selection_strategy
            )
        
        # Update conversion status for processed URLs
        if "url_processing_results" in result:
            for url_result in result["url_processing_results"]:
                url = url_result.get("url", "")
                status = "success" if url_result.get("success", False) else "failed"
                file_path = url_result.get("file_path")
                process_logger.update_conversion_status(url, status, file_path)
        
        # Calculate execution summary
        execution_time = time.time() - start_time
        compiled_results = result.get("compiled_results", {})
        summary = compiled_results.get("summary", {})
        
        process_logger.log_execution_summary(
            total_queries=len(result.get("search_queries", [])),
            successful_searches=summary.get("successful_queries", 0),
            total_results=summary.get("total_results", 0),
            urls_selected=len(result.get("selected_urls", [])),
            documents_created=summary.get("documents_created", 0),
            execution_time=execution_time
        )
        
        # Save process logs
        log_files = process_logger.save_logs()
        
        # Add project integration info to results
        result["project_info"] = {
            "project_name": project_name,
            "project_path": str(project_path),
            "created_new_project": created_new_project,
            "documents_directory": output_directory
        }
        
        result["process_logs"] = {
            "session_id": process_logger.session_id,
            "log_files": {k: str(v) for k, v in log_files.items()}
        }
        
        result["session_summary"] = process_logger.get_session_summary()
        
        logger.info(f"Web sourcing completed for project '{project_name}': "
                   f"{summary.get('documents_created', 0)} documents created in {execution_time:.1f}s")
        
        return result
        
    except Exception as e:
        # Log error and cleanup
        execution_time = time.time() - start_time
        error_msg = f"Web sourcing failed for project '{project_name}': {str(e)}"
        logger.error(error_msg)
        
        # Try to save partial logs
        try:
            process_logger.log_execution_summary(
                total_queries=0,
                successful_searches=0,
                total_results=0,
                urls_selected=0,
                documents_created=0,
                execution_time=execution_time
            )
            log_files = process_logger.save_logs()
        except Exception as log_error:
            logger.warning(f"Failed to save error logs: {str(log_error)}")
            log_files = {}
        
        return {
            "errors": [("project_integration", error_msg)],
            "user_query": user_query,
            "project_info": {
                "project_name": project_name,
                "project_path": str(project_path),
                "created_new_project": created_new_project
            },
            "process_logs": {
                "session_id": getattr(process_logger, 'session_id', 'unknown'),
                "log_files": {k: str(v) for k, v in log_files.items()}
            },
            "search_queries": [],
            "search_results": {},
            "compiled_results": {}
        }