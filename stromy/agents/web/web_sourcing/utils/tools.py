"""
Tools for the Web Sourcing agent.

This module contains tools used by the web sourcing agent for generating search queries
and performing web searches using Tavily Search.
"""

import logging
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
from langchain import chat_models

from stromy.utils.prompt_loader import load_prompts_from_folder

logger = logging.getLogger(__name__)


def generate_search_queries_tool(
    user_query: str, 
    prompt_folder: str, 
    model_name: str = "gpt-4o-mini", 
    temperature: float = 0.7,
    query_languages: Optional[List[str]] = None,
    multilingual_queries: bool = False
) -> Any:
    """
    Generate 10 diverse search queries based on user input using prompts from specified folder.
    
    Args:
        user_query (str): The original user query to generate search variations for
        prompt_folder (str): Path to folder containing search query generation prompts
        model_name (str): LLM model to use for query generation
        temperature (float): Temperature for the LLM
        query_languages (Optional[List[str]]): Languages for query generation (e.g., ["english", "dutch"])
        multilingual_queries (bool): Generate queries in multiple languages
        
    Returns:
        Pydantic model containing list of 10 search queries
    """
    logger.info(f"Generating search queries for user input: {user_query}")
    
    try:
        # Load prompts using the prompt loader from the specified folder
        logger.debug(f"Loading prompts from folder: {prompt_folder}")
        
        # Try to load as a collection of prompt subdirectories first
        prompts = load_prompts_from_folder(prompt_folder)
        
        if prompts:
            # Get the first (and likely only) prompt
            prompt_name = list(prompts.keys())[0]
            prompt = prompts[prompt_name]
            logger.debug(f"Using prompt from subdirectory: {prompt_name}")
        else:
            # If no subdirectories, try to load the folder itself as a prompt
            from stromy.utils.prompt_loader import _create_prompt_from_folder
            from pathlib import Path
            prompt = _create_prompt_from_folder(Path(prompt_folder))
            if not prompt:
                raise ValueError(f"No prompts found in folder: {prompt_folder}")
            logger.debug(f"Using prompt directly from folder: {prompt_folder}")
        
        logger.debug(f"Prompt keys: {prompt.keys}")
        
        # Initialize the model
        logger.debug(f"Initializing model: {model_name} (temperature={temperature})")
        model = chat_models.init_chat_model(f"openai:{model_name}", temperature=temperature)
        
        # Create structured output model
        structured_model = model.with_structured_output(prompt.response_format)
        
        # Prepare template variables
        template_vars = {"user_query": user_query}
        
        # Add multilingual instructions if enabled
        if multilingual_queries and query_languages and len(query_languages) > 1:
            languages_str = " and ".join(query_languages)
            template_vars["language_instruction"] = f"Generate queries in both {languages_str}. Mix the languages across the 10 queries for diversity."
            logger.debug(f"Adding multilingual instruction for languages: {languages_str}")
        else:
            template_vars["language_instruction"] = ""
        
        # Format the prompt with the user query and language instructions
        formatted_messages = prompt.prompt_template.format_messages(**template_vars)
        
        logger.debug(f"Formatted messages: {[msg.content[:100] for msg in formatted_messages]}")
        
        # Generate the search queries
        logger.debug("Invoking model to generate search queries")
        result = structured_model.invoke(formatted_messages)
        
        # Get the queries from the result (assuming it has a 'queries' attribute)
        queries = getattr(result, 'queries', [])
        logger.info(f"Successfully generated {len(queries)} search queries")
        logger.debug(f"Generated queries: {queries}")
        
        return result
        
    except Exception as e:
        error_msg = f"Failed to generate search queries for '{user_query}': {str(e)}"
        logger.error(error_msg)
        
        # Create a fallback result - we need to import the response format for fallback
        try:
            from pydantic import BaseModel, Field
            from typing import List
            
            class FallbackSearchQueries(BaseModel):
                queries: List[str] = Field(description="List of search queries", min_items=10, max_items=10)
            
            fallback_queries = [user_query] * 10
            return FallbackSearchQueries(queries=fallback_queries)
        except Exception:
            # Ultimate fallback - return a simple object with queries attribute
            class SimpleResult:
                def __init__(self, queries):
                    self.queries = queries
            
            return SimpleResult([user_query] * 10)


def execute_tavily_search(query: str, max_results: int = 20, api_key: Optional[str] = None, country: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Execute a search using Tavily Search API.
    
    Args:
        query (str): Search query to execute
        max_results (int): Maximum number of results to return
        api_key (Optional[str]): Tavily API key (uses environment variable if not provided)
        country (Optional[str]): Country for regional search (e.g., "netherlands", None for global)
        
    Returns:
        List[Dict[str, Any]]: List of search results with title, url, content, etc.
    """
    logger.debug(f"Executing Tavily search for query: {query} (country: {country})")
    
    try:
        # Import Tavily search tool
        from langchain_tavily import TavilySearch
        
        # Initialize the search tool with correct class
        search_kwargs = {"max_results": max_results}
        if api_key:
            search_kwargs["tavily_api_key"] = api_key
            
        tavily_search = TavilySearch(**search_kwargs)
        
        # Prepare search parameters
        search_params = {"query": query}
        if country:  # Only add country if specified
            search_params["country"] = country
            logger.debug(f"Using regional search for country: {country}")
        else:
            logger.debug("Using global search (no country specified)")
        
        # Execute the search - TavilySearch returns a dict with 'results' key
        response = tavily_search.invoke(search_params)
        
        logger.info(f"Tavily response type: {type(response)}")
        
        # TavilySearch returns a dict with 'results' key containing the actual search results
        if isinstance(response, dict) and 'results' in response:
            results = response['results']
            logger.info(f"Found {len(results)} search results")
            
            formatted_results = []
            for result in results:
                if isinstance(result, dict):
                    formatted_result = {
                        "title": result.get("title", ""),
                        "url": result.get("url", ""),
                        "content": result.get("content", ""),
                        "score": result.get("score", 0),
                        "query": query
                    }
                    formatted_results.append(formatted_result)
                    logger.debug(f"Formatted result: {formatted_result['title'][:50]}...")
            
            logger.info(f"Successfully formatted {len(formatted_results)} Tavily search results")
            return formatted_results
        
        elif isinstance(response, str):
            # Fallback for string response
            return [{"title": "Tavily Search Result", "url": "", "content": response, "query": query}]
        
        else:
            logger.warning(f"Unexpected Tavily response format: {type(response)}")
            logger.warning(f"Response keys: {list(response.keys()) if isinstance(response, dict) else 'N/A'}")
            return [{"title": "Search Result", "url": "", "content": str(response), "query": query}]
            
    except ImportError:
        error_msg = "langchain-tavily is not installed. Please install with: pip install langchain-tavily"
        logger.error(error_msg)
        return [{"title": "Error", "url": "", "content": error_msg, "query": query}]
        
    except Exception as e:
        error_msg = f"Failed to execute Tavily search for query '{query}': {str(e)}"
        logger.error(error_msg)
        return [{"title": "Error", "url": "", "content": error_msg, "query": query}]


def execute_multiple_searches(
    queries: List[str], 
    max_results_per_query: int = 20, 
    api_key: Optional[str] = None,
    country: Optional[str] = None
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Execute multiple Tavily searches for a list of queries.
    
    Args:
        queries (List[str]): List of search queries to execute
        max_results_per_query (int): Maximum results per query
        api_key (Optional[str]): Tavily API key
        country (Optional[str]): Country for regional search (e.g., "netherlands", None for global)
        
    Returns:
        Dict[str, List[Dict[str, Any]]]: Dictionary mapping queries to their results
    """
    logger.info(f"Executing {len(queries)} Tavily searches with {max_results_per_query} results each (country: {country})")
    
    results = {}
    for i, query in enumerate(queries, 1):
        logger.debug(f"Executing search {i}/{len(queries)}: {query}")
        query_results = execute_tavily_search(query, max_results_per_query, api_key, country)
        results[query] = query_results
        
    successful_searches = sum(1 for query_results in results.values() 
                            if query_results and not any(result.get("title") == "Error" for result in query_results))
    
    logger.info(f"Completed {successful_searches}/{len(queries)} successful searches")
    
    return results