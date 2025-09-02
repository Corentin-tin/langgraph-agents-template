"""Tools for the CF Miner Agent."""

from typing import Any, Callable, List

# CF Miner is a data processing agent that doesn't require interactive tools
# It processes files in batches and doesn't need tool calling capabilities
# This file is maintained for consistency with the agent template structure

# List of tools (empty for CF Miner as it's a non-interactive processing agent)
TOOLS: List[Callable[..., Any]] = [
    # CF Miner performs batch document processing without interactive tools
]