"""Tools for the Retrieval Agent."""

from typing import Any, Callable, List


async def search_documents(query: str) -> dict:
    """Search through indexed documents for relevant information.
    
    This tool is used internally by the retrieval system and is not directly
    accessible to the user. The retrieval is handled by the graph nodes.
    
    Args:
        query (str): The search query to use for document retrieval.
        
    Returns:
        dict: Dictionary containing search results and metadata.
    """
    return {"message": "Document search is handled internally by the retrieval nodes."}


# List all available tools for the agent
# Note: Retrieval agents typically don't need external tools as their main
# functionality is handled through the retrieval nodes and vector stores
TOOLS: List[Callable[..., Any]] = [
    # Add any external tools the retrieval agent might need
    # Example: web_search, calculator, etc.
]