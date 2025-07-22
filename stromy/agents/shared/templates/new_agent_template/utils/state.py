"""
State and configuration definitions for Your Agent.
"""

from dataclasses import dataclass
from typing import TypedDict

class YourAgentConfiguration(TypedDict):
    """Configuration for your agent. Add any agent-specific parameters here."""
    # Add any additional configuration parameters specific to your agent
    # Example:
    # custom_parameter: str
    pass


class YourAgentState(TypedDict):
    """State for your agent. Add any agent-specific state fields here."""
    # Add any additional state fields specific to your agent
    # Example:
    # custom_field: str = ""
    pass