"""Tools for the Data Enrichment Agent."""

import json
from typing import Any, Callable, List, Optional, cast

import aiohttp
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import InjectedToolArg
from langgraph.prebuilt import InjectedState
from langgraph.runtime import Runtime
from typing_extensions import Annotated
from langchain.chat_models import init_chat_model

from .state import DataEnrichmentAgentState
from .context import DataEnrichmentAgentContext


async def search(
    query: str, *, config: Annotated[RunnableConfig, InjectedToolArg]
) -> Optional[List[dict[str, Any]]]:
    """Query a search engine.

    This function queries the web to fetch comprehensive, accurate, and trusted results. It's particularly useful
    for answering questions about current events. Provide as much context in the query as needed to ensure high recall.
    """
    # Get context through runtime config
    runtime = Runtime.from_config(config)
    if hasattr(runtime, 'context'):
        max_results = runtime.context.max_search_results
    else:
        max_results = 10  # Default fallback
    
    wrapped = TavilySearchResults(max_results=max_results)
    result = await wrapped.ainvoke({"query": query})
    return cast(List[dict[str, Any]], result)


async def scrape_website(
    url: str,
    *,
    state: Annotated[DataEnrichmentAgentState, InjectedState],
    config: Annotated[RunnableConfig, InjectedToolArg],
) -> str:
    """Scrape and summarize content from a given URL.

    Returns:
        str: A summary of the scraped content, tailored to the extraction schema.
    """
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            content = await response.text()

    # Get runtime context and ensure prompts are loaded
    runtime = Runtime.from_config(config)
    await runtime.context.ensure_prompts_loaded()
    
    # Get the scrape_website prompt from the context
    scrape_prompt = runtime.context.prompts["scrape_website"]
    
    # Format the prompt with template variables
    template_vars = {
        "info": json.dumps(state["extraction_schema"], indent=2),
        "url": url,
        "content": content[:40_000],
    }
    
    formatted_messages = scrape_prompt.prompt_template.format_messages(**template_vars)
    
    # Initialize model and get response
    raw_model = init_chat_model(runtime.context.model)
    result = await raw_model.ainvoke(formatted_messages)
    return str(result.content)


# List all available tools
TOOLS: List[Callable[..., Any]] = [
    search,
    scrape_website,
]