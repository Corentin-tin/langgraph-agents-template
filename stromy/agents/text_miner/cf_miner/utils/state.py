from typing import List, Tuple, Optional, TypedDict, Dict, Any
from langchain_core.prompts.chat import (
    ChatPromptTemplate,
)
from dataclasses import dataclass, field
from pydantic import BaseModel

from stromy.utils.prompt_loader import Prompt
from stromy.agents.shared.states import StandardAgentState, StandardAgentConfiguration

class CFMinerConfiguration(StandardAgentConfiguration):
    """Configurable parameters for the context free extractor agent."""
    pass

@dataclass
class CFMinerState(StandardAgentState):
    """Input state for the CF Miner agent."""
    pass