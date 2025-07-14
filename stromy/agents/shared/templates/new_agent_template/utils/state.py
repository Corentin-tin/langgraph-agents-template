"""
State and configuration definitions for Your Agent.
"""

from dataclasses import dataclass
from stromy.agents.shared.states import StandardAgentState, StandardAgentConfiguration


class YourAgentConfiguration(StandardAgentConfiguration):
    """Configuration for your agent. Add any agent-specific parameters here."""
    # Add any additional configuration parameters specific to your agent
    # Example:
    # custom_parameter: str
    pass


@dataclass
class YourAgentState(StandardAgentState):
    """State for your agent. Add any agent-specific state fields here."""
    # Add any additional state fields specific to your agent
    # Example:
    # custom_field: str = ""
    pass