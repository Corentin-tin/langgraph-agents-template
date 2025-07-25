"""
Node functions for the Web Sourcing agent.

This module contains the node functions that implement the web sourcing workflow:
query initialization, search query generation, search execution, and result compilation.
"""

import logging
from typing import Dict, Any, List
from urllib.parse import urlparse
from collections import defaultdict
from .state import WebSourcingState
from .tools import generate_search_queries_tool, execute_multiple_searches
from stromy.utils.url_to_markdown import convert_multiple_urls

logger = logging.getLogger(__name__)


def initialize_user_query(state: WebSourcingState, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Initialize the user query from configuration.
    
    Args:
        state (WebSourcingState): Current agent state
        config (Dict[str, Any]): Configuration dictionary
        
    Returns:
        Dict[str, Any]: Updated state with user_query
    """
    configuration = config.get("configurable", {})
    user_query = configuration.get("user_query", state.get("user_query", ""))
    
    if not user_query:
        error_msg = "No user query provided in configuration or state"
        logger.error(error_msg)
        return {"errors": [("initialization", error_msg)]}
    
    logger.info(f"Initialized user query: {user_query}")
    
    return {
        "user_query": user_query
    }


def generate_search_queries(state: WebSourcingState, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate 10 diverse search queries based on the user input.
    
    Args:
        state (WebSourcingState): Current agent state
        config (Dict[str, Any]): Configuration dictionary
        
    Returns:
        Dict[str, Any]: Updated state with search_queries
    """
    configuration = config.get("configurable", {})
    user_query = state.get("user_query", "")
    
    if not user_query:
        error_msg = "No user query found in state for search query generation"
        logger.error(error_msg)
        return {"errors": [("search_generation", error_msg)]}
    
    # Get prompt folder configuration
    prompt_folder = configuration.get("prompt_folder", "")
    if not prompt_folder:
        error_msg = "No prompt_folder found in configuration"
        logger.error(error_msg)
        return {"errors": [("search_generation", error_msg)]}
    
    # Get model configuration
    model_name = configuration.get("model", "gpt-4o-mini")
    temperature = configuration.get("model_temperature", 0)
    
    # Get language configuration
    query_languages = configuration.get("query_languages", ["english"])
    multilingual_queries = configuration.get("multilingual_queries", False)
    
    logger.info(f"Generating search queries for: {user_query}")
    logger.debug(f"Language config: languages={query_languages}, multilingual={multilingual_queries}")
    
    try:
        # Use the search query generation tool
        search_queries_result = generate_search_queries_tool(
            user_query=user_query,
            prompt_folder=prompt_folder,
            model_name=model_name,
            temperature=temperature,
            query_languages=query_languages,
            multilingual_queries=multilingual_queries
        )
        
        search_queries = search_queries_result.queries
        
        if len(search_queries) != 10:
            logger.warning(f"Expected 10 search queries, got {len(search_queries)}")
        
        logger.info(f"Successfully generated {len(search_queries)} search queries")
        logger.debug(f"Generated queries: {search_queries}")
        
        return {
            "search_queries": search_queries
        }
        
    except Exception as e:
        error_msg = f"Failed to generate search queries: {str(e)}"
        logger.error(error_msg)
        return {"errors": [("search_generation", error_msg)]}


def execute_searches(state: WebSourcingState, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute Tavily searches for all generated queries.
    
    Args:
        state (WebSourcingState): Current agent state
        config (Dict[str, Any]): Configuration dictionary
        
    Returns:
        Dict[str, Any]: Updated state with search_results
    """
    configuration = config.get("configurable", {})
    search_queries = state.get("search_queries", [])
    
    if not search_queries:
        error_msg = "No search queries found in state for search execution"
        logger.error(error_msg)
        return {"errors": [("search_execution", error_msg)]}
    
    # Get search configuration
    max_results_per_query = configuration.get("max_results_per_query", 20)
    tavily_api_key = configuration.get("tavily_api_key")
    search_country = configuration.get("search_country")
    
    logger.info(f"Executing searches for {len(search_queries)} queries with {max_results_per_query} results each")
    logger.debug(f"Search config: country={search_country}")
    
    try:
        # Execute all searches using the tool
        search_results = execute_multiple_searches(
            queries=search_queries,
            max_results_per_query=max_results_per_query,
            api_key=tavily_api_key,
            country=search_country
        )
        
        # Count total results
        total_results = sum(len(results) for results in search_results.values())
        successful_queries = sum(1 for results in search_results.values() 
                               if results and not any(result.get("title") == "Error" for result in results))
        
        logger.info(f"Search execution completed: {successful_queries}/{len(search_queries)} successful queries, {total_results} total results")
        
        return {
            "search_results": search_results
        }
        
    except Exception as e:
        error_msg = f"Failed to execute searches: {str(e)}"
        logger.error(error_msg)
        return {"errors": [("search_execution", error_msg)]}


def compile_results(state: WebSourcingState, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compile and structure the final search results.
    
    Args:
        state (WebSourcingState): Current agent state
        config (Dict[str, Any]): Configuration dictionary
        
    Returns:
        Dict[str, Any]: Updated state with compiled_results
    """
    user_query = state.get("user_query", "")
    search_queries = state.get("search_queries", [])
    search_results = state.get("search_results", {})
    
    logger.info("Compiling final search results")
    
    try:
        # Compile comprehensive results
        compiled_results = {
            "user_query": user_query,
            "search_queries": search_queries,
            "search_results": search_results,
            "summary": {
                "total_queries": len(search_queries),
                "total_results": sum(len(results) for results in search_results.values()),
                "successful_queries": sum(1 for results in search_results.values() 
                                        if results and not any(result.get("title") == "Error" for result in results)),
                "queries_with_results": len([q for q, results in search_results.items() if results])
            }
        }
        
        # Create a flattened list of all results for easy access
        all_results = []
        for query, results in search_results.items():
            for result in results:
                result_with_query = dict(result)
                result_with_query["source_query"] = query
                all_results.append(result_with_query)
        
        compiled_results["all_results"] = all_results
        
        logger.info(f"Compilation completed: {compiled_results['summary']['total_results']} total results from {compiled_results['summary']['successful_queries']} successful queries")
        
        return {
            "compiled_results": compiled_results
        }
        
    except Exception as e:
        error_msg = f"Failed to compile results: {str(e)}"
        logger.error(error_msg)
        return {"errors": [("result_compilation", error_msg)]}


def select_urls_for_processing(state: WebSourcingState, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Select URLs from search results for markdown conversion.
    
    Args:
        state (WebSourcingState): Current agent state
        config (Dict[str, Any]): Configuration dictionary
        
    Returns:
        Dict[str, Any]: Updated state with selected_urls
    """
    configuration = config.get("configurable", {})
    search_results = state.get("search_results", {})
    
    if not search_results:
        error_msg = "No search results found in state for URL selection"
        logger.error(error_msg)
        return {"errors": [("url_selection", error_msg)]}
    
    # Get configuration with defaults
    max_urls_to_process = configuration.get("max_urls_to_process", 10)
    selection_strategy = configuration.get("url_selection_strategy", "top_n")
    min_score_threshold = configuration.get("min_score_threshold", 0.5)
    max_urls_per_domain = configuration.get("max_urls_per_domain", 2)
    
    logger.info(f"Selecting URLs using strategy: {selection_strategy}")
    logger.debug(f"Config: max_urls={max_urls_to_process}, min_score={min_score_threshold}, max_per_domain={max_urls_per_domain}")
    
    try:
        # Flatten all search results into a single list
        all_results = []
        for query, results in search_results.items():
            for result in results:
                if isinstance(result, dict) and result.get("url"):
                    result_with_query = dict(result)
                    result_with_query["source_query"] = query
                    all_results.append(result_with_query)
        
        logger.info(f"Found {len(all_results)} total URLs from search results")
        
        # Apply selection strategy
        if selection_strategy == "top_n":
            selected = _select_top_n_urls(all_results, max_urls_to_process)
        elif selection_strategy == "threshold":
            selected = _select_threshold_urls(all_results, min_score_threshold, max_urls_to_process)
        elif selection_strategy == "diversity":
            selected = _select_diverse_urls(all_results, max_urls_to_process, max_urls_per_domain)
        else:
            logger.warning(f"Unknown selection strategy '{selection_strategy}', using top_n")
            selected = _select_top_n_urls(all_results, max_urls_to_process)
        
        logger.info(f"Selected {len(selected)} URLs for markdown conversion")
        
        return {
            "selected_urls": selected
        }
        
    except Exception as e:
        error_msg = f"Failed to select URLs: {str(e)}"
        logger.error(error_msg)
        return {"errors": [("url_selection", error_msg)]}


def convert_urls_to_markdown(state: WebSourcingState, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert selected URLs to markdown files.
    
    Args:
        state (WebSourcingState): Current agent state
        config (Dict[str, Any]): Configuration dictionary
        
    Returns:
        Dict[str, Any]: Updated state with markdown_files and url_processing_results
    """
    configuration = config.get("configurable", {})
    selected_urls = state.get("selected_urls", [])
    
    if not selected_urls:
        error_msg = "No selected URLs found in state for markdown conversion"
        logger.error(error_msg)
        return {"errors": [("markdown_conversion", error_msg)]}
    
    # Get configuration with defaults
    output_directory = configuration.get("output_directory", "./markdown_output")
    enable_plugins = configuration.get("enable_markitdown_plugins", False)
    llm_model = configuration.get("markitdown_llm_model")
    max_workers = configuration.get("max_conversion_workers", 3)
    
    logger.info(f"Converting {len(selected_urls)} URLs to markdown files")
    logger.debug(f"Config: output_dir={output_directory}, plugins={enable_plugins}, workers={max_workers}")
    
    try:
        # Extract URLs from selected_urls (which contains metadata)
        urls_to_convert = [url_data["url"] for url_data in selected_urls if url_data.get("url")]
        
        if not urls_to_convert:
            error_msg = "No valid URLs found in selected_urls"
            logger.error(error_msg)
            return {"errors": [("markdown_conversion", error_msg)]}
        
        # Convert URLs to markdown files using the utility function
        processing_results = convert_multiple_urls(
            urls=urls_to_convert,
            output_directory=output_directory,
            filename_pattern="{index:03d}_{domain}.md",
            enable_plugins=enable_plugins,
            llm_model=llm_model,
            max_workers=max_workers
        )
        
        # Collect successfully created files
        markdown_files = []
        errors = []
        
        for url, (success, message) in processing_results.items():
            if success:
                # Extract filename from success message
                if "Successfully saved markdown to" in message:
                    try:
                        filepath = message.split("Successfully saved markdown to ")[1].split(" (")[0]
                        markdown_files.append(filepath)
                    except (IndexError, AttributeError):
                        logger.warning(f"Could not extract filename from success message: {message}")
            else:
                errors.append(("markdown_conversion", f"Failed to convert URL '{url}': {message}"))
        
        success_count = len(markdown_files)
        logger.info(f"Markdown conversion completed: {success_count}/{len(urls_to_convert)} successful conversions")
        
        result = {
            "markdown_files": markdown_files,
            "url_processing_results": processing_results
        }
        
        if errors:
            result["errors"] = errors
            logger.warning(f"Encountered {len(errors)} errors during markdown conversion")
        
        return result
        
    except Exception as e:
        error_msg = f"Failed to convert URLs to markdown: {str(e)}"
        logger.error(error_msg)
        return {"errors": [("markdown_conversion", error_msg)]}


def _select_top_n_urls(all_results: List[Dict[str, Any]], max_urls: int) -> List[Dict[str, Any]]:
    """Select top N URLs by score."""
    # Sort by score (highest first), handle missing scores
    sorted_results = sorted(
        all_results, 
        key=lambda x: x.get("score", 0), 
        reverse=True
    )
    return sorted_results[:max_urls]


def _select_threshold_urls(all_results: List[Dict[str, Any]], min_score: float, max_urls: int) -> List[Dict[str, Any]]:
    """Select URLs above score threshold."""
    # Filter by minimum score
    filtered_results = [
        result for result in all_results 
        if result.get("score", 0) >= min_score
    ]
    
    # Sort by score and limit
    sorted_results = sorted(
        filtered_results, 
        key=lambda x: x.get("score", 0), 
        reverse=True
    )
    return sorted_results[:max_urls]


def _select_diverse_urls(all_results: List[Dict[str, Any]], max_urls: int, max_per_domain: int) -> List[Dict[str, Any]]:
    """Select URLs with domain diversity."""
    # Group by domain
    domain_groups = defaultdict(list)
    for result in all_results:
        url = result.get("url", "")
        if url:
            try:
                domain = urlparse(url).netloc.lower()
                domain_groups[domain].append(result)
            except Exception:
                # Handle malformed URLs
                domain_groups["unknown"].append(result)
    
    # Sort results within each domain by score
    for domain in domain_groups:
        domain_groups[domain].sort(key=lambda x: x.get("score", 0), reverse=True)
    
    # Select up to max_per_domain from each domain
    selected = []
    
    # Round-robin selection to ensure diversity
    domain_lists = list(domain_groups.values())
    max_rounds = max(len(domain_list) for domain_list in domain_lists) if domain_lists else 0
    
    for round_idx in range(max_rounds):
        for domain_list in domain_lists:
            if len(selected) >= max_urls:
                break
            if round_idx < len(domain_list):
                # Check if we haven't exceeded max_per_domain for this domain
                domain = urlparse(domain_list[round_idx].get("url", "")).netloc.lower()
                current_domain_count = sum(1 for s in selected if urlparse(s.get("url", "")).netloc.lower() == domain)
                if current_domain_count < max_per_domain:
                    selected.append(domain_list[round_idx])
        
        if len(selected) >= max_urls:
            break
    
    return selected[:max_urls]