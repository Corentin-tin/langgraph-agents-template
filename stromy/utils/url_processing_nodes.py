"""
Example node functions for URL processing in LangGraph agents.

This module demonstrates how to integrate URL-to-markdown conversion utilities
into LangGraph agent workflows, following patterns from existing agents.
"""

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, Any, List

from .url_to_markdown import convert_url_to_markdown_file, convert_multiple_urls

logger = logging.getLogger(__name__)


def process_urls_to_markdown_files(state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Node function to process URLs and convert them to markdown files.
    
    This function can be used in LangGraph agent workflows to convert URLs
    to markdown content and save them to files for further processing.
    
    Expected state fields:
        - urls (List[str]): List of URLs to process
        - output_directory (str): Directory to save markdown files
        - url_processing_config (Dict, optional): Configuration for URL processing
    
    Configuration options:
        - enable_plugins (bool): Enable MarkItDown plugins (default: False)
        - llm_model (str, optional): LLM model for enhanced processing
        - max_workers (int): Number of parallel workers (default: 1)
        - filename_pattern (str): Pattern for output filenames
    
    Returns:
        Dict containing:
            - markdown_files (List[str]): Paths to created markdown files
            - processing_results (Dict): Detailed results for each URL
            - errors (List, optional): Any errors encountered
    """
    urls = state.get("urls", [])
    if not urls:
        logger.warning("No URLs found in state")
        return {"markdown_files": [], "processing_results": {}}
    
    output_directory = state.get("output_directory", ".")
    url_config = state.get("url_processing_config", {})
    
    # Extract configuration with defaults
    configuration = config.get("configurable", {})
    enable_plugins = url_config.get("enable_plugins", configuration.get("enable_plugins", False))
    llm_model = url_config.get("llm_model", configuration.get("llm_model"))
    max_workers = url_config.get("max_workers", configuration.get("max_workers", 1))
    filename_pattern = url_config.get("filename_pattern", "{index}_{domain}.md")
    
    logger.info(f"Processing {len(urls)} URLs to markdown files")
    logger.debug(f"Configuration: plugins={enable_plugins}, llm_model={llm_model}, workers={max_workers}")
    
    try:
        # Convert URLs to markdown files
        processing_results = convert_multiple_urls(
            urls=urls,
            output_directory=output_directory,
            filename_pattern=filename_pattern,
            enable_plugins=enable_plugins,
            llm_model=llm_model,
            max_workers=max_workers
        )
        
        # Collect successfully created files
        markdown_files = []
        errors = []
        
        for url, (success, message) in processing_results.items():
            if success:
                # Extract filename from success message if possible
                if "Successfully saved markdown to" in message:
                    # Parse the filename from the message
                    try:
                        filepath = message.split("Successfully saved markdown to ")[1].split(" (")[0]
                        markdown_files.append(filepath)
                    except (IndexError, AttributeError):
                        logger.warning(f"Could not extract filename from success message: {message}")
            else:
                errors.append(("url_processing", f"Failed to process URL '{url}': {message}"))
        
        success_count = len(markdown_files)
        logger.info(f"URL processing completed: {success_count}/{len(urls)} URLs successfully converted to markdown")
        
        result = {
            "markdown_files": markdown_files,
            "processing_results": processing_results
        }
        
        if errors:
            result["errors"] = errors
            logger.warning(f"Encountered {len(errors)} errors during URL processing")
        
        return result
        
    except Exception as e:
        error_msg = f"URL processing failed: {str(e)}"
        logger.error(error_msg)
        return {"errors": [("url_processing", error_msg)], "markdown_files": [], "processing_results": {}}


def process_single_url_to_markdown(url: str, output_path: str, config: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Process a single URL to markdown file - designed for use in agent nodes.
    
    This function mirrors the pattern used in CF Miner's process_single_file_prompt
    for consistency with existing agent architectures.
    
    Args:
        url (str): URL to convert to markdown
        output_path (str): Path where to save the markdown file
        config (Dict[str, Any], optional): Configuration dictionary
    
    Returns:
        Dict containing:
            - success (bool): Whether the conversion was successful
            - output_path (str): Path to the created file (if successful)
            - message (str): Success message or error description
            - url (str): Original URL for reference
    """
    if config is None:
        config = {}
    
    configuration = config.get("configurable", {})
    enable_plugins = configuration.get("enable_plugins", False)
    llm_model = configuration.get("llm_model")
    
    logger.debug(f"Processing single URL to markdown: {url} -> {output_path}")
    
    try:
        success, message = convert_url_to_markdown_file(
            url=url,
            output_path=output_path,
            enable_plugins=enable_plugins,
            llm_model=llm_model
        )
        
        result = {
            "success": success,
            "output_path": output_path if success else None,
            "message": message,
            "url": url
        }
        
        if success:
            logger.debug(f"Successfully processed URL '{url}' to '{output_path}'")
        else:
            logger.error(f"Failed to process URL '{url}': {message}")
        
        return result
        
    except Exception as e:
        error_msg = f"Failed to process URL '{url}': {str(e)}"
        logger.error(error_msg)
        return {
            "success": False,
            "output_path": None,
            "message": error_msg,
            "url": url
        }


def initialize_url_list_from_config(state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Initialize URL list from configuration, similar to initialize_files_list.
    
    This node function extracts URLs from various sources and prepares them
    for processing, following the pattern used in shared node functions.
    
    Expected configuration:
        - urls (List[str]): Direct list of URLs
        - url_file (str): Path to file containing URLs (one per line)
        - url_sources (Dict): Various URL sources configuration
    
    Returns:
        Dict containing:
            - urls (List[str]): List of URLs to process
            - url_count (int): Number of URLs found
    """
    configuration = config.get("configurable", {})
    
    urls = []
    
    # 1. Direct URLs from configuration
    direct_urls = configuration.get("urls", state.get("urls", []))
    if direct_urls:
        urls.extend(direct_urls)
        logger.debug(f"Added {len(direct_urls)} URLs from direct configuration")
    
    # 2. URLs from file
    url_file = configuration.get("url_file", state.get("url_file"))
    if url_file:
        try:
            url_file_path = Path(url_file)
            if url_file_path.exists():
                file_urls = url_file_path.read_text(encoding='utf-8').strip().split('\n')
                file_urls = [url.strip() for url in file_urls if url.strip()]
                urls.extend(file_urls)
                logger.debug(f"Added {len(file_urls)} URLs from file: {url_file}")
            else:
                logger.warning(f"URL file not found: {url_file}")
        except Exception as e:
            logger.error(f"Failed to read URLs from file {url_file}: {str(e)}")
    
    # 3. URLs from various sources (extensible pattern)
    url_sources = configuration.get("url_sources", state.get("url_sources", {}))
    for source_name, source_config in url_sources.items():
        try:
            # This could be extended to support different URL sources
            # like RSS feeds, sitemaps, API endpoints, etc.
            if source_name == "list" and isinstance(source_config, list):
                urls.extend(source_config)
                logger.debug(f"Added {len(source_config)} URLs from source '{source_name}'")
        except Exception as e:
            logger.error(f"Failed to process URL source '{source_name}': {str(e)}")
    
    # Remove duplicates while preserving order
    unique_urls = []
    seen = set()
    for url in urls:
        if url not in seen:
            unique_urls.append(url)
            seen.add(url)
    
    logger.info(f"Initialized {len(unique_urls)} unique URLs for processing")
    
    return {
        "urls": unique_urls,
        "url_count": len(unique_urls)
    }