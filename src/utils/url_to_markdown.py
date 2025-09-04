"""
URL to Markdown conversion utilities using Microsoft MarkItDown library.

This module provides functionality to convert URLs to markdown content and save them as files,
following the project's patterns for error handling, logging, and parallel processing.
"""

import logging
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Initialize logger
logger = logging.getLogger(__name__)


def validate_url(url: str) -> Tuple[bool, str]:
    """
    Validate if a given string is a valid URL.
    
    Args:
        url (str): The URL string to validate.
        
    Returns:
        Tuple[bool, str]: A tuple containing:
            - is_valid (bool): True if URL is valid.
            - message (str): Success message or error description.
    """
    if not url or not isinstance(url, str):
        return False, "URL cannot be empty or non-string"
    
    try:
        parsed = urllib.parse.urlparse(url.strip())
        if not parsed.scheme:
            return False, "URL must include a scheme (http:// or https://)"
        if not parsed.netloc:
            return False, "URL must include a network location (domain)"
        if parsed.scheme not in ['http', 'https']:
            return False, "URL must use http or https scheme"
        
        return True, "Valid URL"
        
    except Exception as e:
        return False, f"URL parsing error: {str(e)}"


def convert_url_to_markdown(
    url: str,
    enable_plugins: bool = False,
    llm_model: Optional[str] = None
) -> Tuple[bool, str, str]:
    """
    Convert a URL to markdown content without saving to file.
    
    Args:
        url (str): The URL to convert to markdown.
        enable_plugins (bool): Enable MarkItDown plugins for enhanced processing.
        llm_model (Optional[str]): LLM model name for enhanced processing (e.g., "gpt-4o").
        
    Returns:
        Tuple[bool, str, str]: A tuple containing:
            - success (bool): True if conversion was successful.
            - content (str): The markdown content (empty if failed).
            - message (str): Success message or error description.
    """
    # Validate URL first
    is_valid, validation_msg = validate_url(url)
    if not is_valid:
        logger.error(f"URL validation failed for '{url}': {validation_msg}")
        return False, "", validation_msg
    
    try:
        # Import MarkItDown (lazy import to handle missing dependency gracefully)
        try:
            from markitdown import MarkItDown
        except ImportError as e:
            error_msg = (
                "MarkItDown library is not installed. "
                "Please install with: pip install 'markitdown[all]' or pip install 'langgraph-agents-template[url-processing]'"
            )
            logger.error(error_msg)
            return False, "", error_msg
        
        # Initialize MarkItDown with configuration
        logger.debug(f"Initializing MarkItDown with plugins={enable_plugins}, llm_model={llm_model}")
        md = MarkItDown(enable_plugins=enable_plugins, llm_model=llm_model)
        
        # Convert URL to markdown
        logger.info(f"Converting URL to markdown: {url}")
        result = md.convert(url)
        
        if not result or not hasattr(result, 'text_content'):
            return False, "", "MarkItDown returned invalid result"
        
        markdown_content = result.text_content
        if not markdown_content:
            return False, "", "MarkItDown returned empty content"
        
        logger.info(f"Successfully converted URL to markdown ({len(markdown_content)} characters): {url}")
        return True, markdown_content, "Conversion successful"
        
    except Exception as e:
        error_msg = f"Failed to convert URL '{url}' to markdown: {str(e)}"
        logger.error(error_msg)
        return False, "", error_msg


def convert_url_to_markdown_file(
    url: str,
    output_path: str,
    enable_plugins: bool = False,
    llm_model: Optional[str] = None,
    encoding: str = 'utf-8'
) -> Tuple[bool, str]:
    """
    Convert a URL to markdown content and save it to a file.
    
    Args:
        url (str): The URL to convert to markdown.
        output_path (str): Path where to save the markdown file.
        enable_plugins (bool): Enable MarkItDown plugins for enhanced processing.
        llm_model (Optional[str]): LLM model name for enhanced processing (e.g., "gpt-4o").
        encoding (str): File encoding to use for saving.
        
    Returns:
        Tuple[bool, str]: A tuple containing:
            - success (bool): True if conversion and saving was successful.
            - message (str): Success message or error description.
    """
    # Convert URL to markdown content
    success, markdown_content, message = convert_url_to_markdown(
        url=url,
        enable_plugins=enable_plugins,
        llm_model=llm_model
    )
    
    if not success:
        return False, message
    
    try:
        # Prepare output path
        output_file = Path(output_path)
        
        # Create parent directories if they don't exist
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Write markdown content to file
        output_file.write_text(markdown_content, encoding=encoding)
        
        success_msg = f"Successfully saved markdown to {output_path} ({len(markdown_content)} characters)"
        logger.info(success_msg)
        return True, success_msg
        
    except Exception as e:
        error_msg = f"Failed to save markdown to '{output_path}': {str(e)}"
        logger.error(error_msg)
        return False, error_msg


def convert_multiple_urls(
    urls: List[str],
    output_directory: str,
    filename_pattern: str = "{index}_{domain}.md",
    enable_plugins: bool = False,
    llm_model: Optional[str] = None,
    max_workers: int = 1,
    encoding: str = 'utf-8'
) -> Dict[str, Tuple[bool, str]]:
    """
    Convert multiple URLs to markdown files with parallel processing support.
    
    Args:
        urls (List[str]): List of URLs to convert.
        output_directory (str): Directory where to save markdown files.
        filename_pattern (str): Pattern for output filenames. Available variables:
                               {index}, {domain}, {path}, {url_hash}
        enable_plugins (bool): Enable MarkItDown plugins for enhanced processing.
        llm_model (Optional[str]): LLM model name for enhanced processing.
        max_workers (int): Number of parallel workers (1 for sequential processing).
        encoding (str): File encoding to use for saving.
        
    Returns:
        Dict[str, Tuple[bool, str]]: Dictionary mapping URLs to (success, message) tuples.
    """
    if not urls:
        logger.warning("No URLs provided for conversion")
        return {}
    
    logger.info(f"Converting {len(urls)} URLs with {max_workers} workers")
    
    # Prepare output directory
    output_dir = Path(output_directory)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    def process_single_url(url_data: Tuple[int, str]) -> Tuple[str, bool, str]:
        """Process a single URL - designed for parallel execution."""
        index, url = url_data
        
        try:
            # Generate filename from pattern
            parsed_url = urllib.parse.urlparse(url)
            domain = parsed_url.netloc.replace('www.', '').replace(':', '_')
            path = parsed_url.path.strip('/').replace('/', '_') or 'index'
            url_hash = str(hash(url))[-8:]  # Last 8 chars of hash
            
            filename = filename_pattern.format(
                index=index,
                domain=domain,
                path=path,
                url_hash=url_hash
            )
            
            # Ensure filename is safe for filesystem
            filename = "".join(c for c in filename if c.isalnum() or c in '.-_').strip()
            if not filename.endswith('.md'):
                filename += '.md'
            
            output_path = output_dir / filename
            
            # Convert and save
            success, message = convert_url_to_markdown_file(
                url=url,
                output_path=str(output_path),
                enable_plugins=enable_plugins,
                llm_model=llm_model,
                encoding=encoding
            )
            
            return url, success, message
            
        except Exception as e:
            error_msg = f"Failed to process URL '{url}': {str(e)}"
            logger.error(error_msg)
            return url, False, error_msg
    
    results = {}
    
    if max_workers == 1:
        # Sequential processing
        logger.info("Starting sequential URL processing")
        for i, url in enumerate(urls):
            url, success, message = process_single_url((i, url))
            results[url] = (success, message)
    else:
        # Parallel processing
        logger.info(f"Starting parallel URL processing with {max_workers} workers")
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_url = {
                executor.submit(process_single_url, (i, url)): url
                for i, url in enumerate(urls)
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_url):
                url, success, message = future.result()
                results[url] = (success, message)
    
    # Log summary
    successful_count = sum(1 for success, _ in results.values() if success)
    logger.info(f"URL conversion completed: {successful_count}/{len(urls)} successful conversions")
    
    return results


def get_safe_filename_from_url(url: str, max_length: int = 100) -> str:
    """
    Generate a safe filename from a URL.
    
    Args:
        url (str): The URL to generate filename from.
        max_length (int): Maximum length of the filename.
        
    Returns:
        str: Safe filename suitable for filesystem use.
    """
    try:
        parsed = urllib.parse.urlparse(url)
        
        # Start with domain
        domain = parsed.netloc.replace('www.', '')
        
        # Add path if available
        path = parsed.path.strip('/')
        if path:
            # Take last part of path or first few parts if short
            path_parts = path.split('/')
            if len(path_parts) == 1:
                filename_base = f"{domain}_{path_parts[0]}"
            else:
                filename_base = f"{domain}_{'_'.join(path_parts[-2:])}"
        else:
            filename_base = domain
        
        # Clean filename: keep only alphanumeric, dots, dashes, underscores
        safe_filename = "".join(c for c in filename_base if c.isalnum() or c in '.-_')
        
        # Truncate if too long
        if len(safe_filename) > max_length - 3:  # Reserve space for .md
            safe_filename = safe_filename[:max_length-3]
        
        # Ensure it ends with .md
        if not safe_filename.endswith('.md'):
            safe_filename += '.md'
        
        return safe_filename
        
    except Exception:
        # Fallback to hash-based filename
        url_hash = str(hash(url))[-8:]
        return f"url_{url_hash}.md"