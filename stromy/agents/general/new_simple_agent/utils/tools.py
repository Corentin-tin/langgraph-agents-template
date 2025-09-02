"""Tools for the New Simple Agent."""

from typing import Any, Callable, List


async def example_tool(parameter: str) -> dict:
    """Example tool function."""
    # Implement tool logic here
    return {"result": f"Processed: {parameter}"}


# List all available tools
TOOLS: List[Callable[..., Any]] = [
    example_tool,
    # Add more tools here
]