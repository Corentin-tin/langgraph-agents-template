from stromy.agents.shared.states.base import BaseAgentState, ExtractionMixin, DatabaseMixin
from stromy.agents.shared.states.configurations import BaseAgentConfiguration, ExtractionConfiguration, DatabaseConfiguration

class CFMinerConfiguration(BaseAgentConfiguration, ExtractionConfiguration, DatabaseConfiguration):
    """Configurable parameters for the context free extractor agent."""
    pass

class CFMinerState(BaseAgentState, ExtractionMixin, DatabaseMixin):
    """Input state for the CF Miner agent."""
    pass