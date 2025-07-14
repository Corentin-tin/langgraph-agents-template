"""
Node functions for Your Agent.

This module imports shared node functions and can contain agent-specific overrides.
"""

import logging
from stromy.agents.shared.nodes import (
    initialize_files_list,
    initialize_prompt_template,
    extract_to_database,
    extract_from_documents,
    process_single_file_prompt
)

logger = logging.getLogger(__name__)

# Export all shared functions for backward compatibility
__all__ = [
    "initialize_files_list",
    "initialize_prompt_template",
    "extract_to_database", 
    "extract_from_documents",
    "process_single_file_prompt"
]

# Add any custom node functions specific to your agent here
# Example:
# def your_custom_node(state: YourAgentState, config: Dict[str, Any]) -> Dict[str, Any]:
#     """Your custom node function."""
#     logger.info("Executing your custom node")
#     # Your custom logic here
#     return {"custom_result": "success"}