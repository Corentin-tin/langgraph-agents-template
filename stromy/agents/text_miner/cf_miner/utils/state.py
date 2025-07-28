"""
State and configuration definitions for the CF Miner agent.

This module defines the TypedDict classes for state management and configuration
following LangGraph best practices for type safety and clarity.
"""

from stromy.agents.shared.states.base import BaseAgentState, ExtractionMixin, DatabaseMixin
from stromy.agents.shared.states.configurations import BaseAgentConfiguration, ExtractionConfiguration, DatabaseConfiguration


class CFMinerConfiguration(BaseAgentConfiguration, ExtractionConfiguration, DatabaseConfiguration):
    """
    Configurable parameters for the context free extractor agent.
    
    Inherits all configuration parameters from:
    - BaseAgentConfiguration: folder_path, recursive, file_extensions, prompt_folder, template_variables, model, model_temperature
    - ExtractionConfiguration: max_workers
    - DatabaseConfiguration: output_folder, key_name, enable_normalization, visualize
    """
    pass


class CFMinerState(BaseAgentState, ExtractionMixin, DatabaseMixin):
    """
    State schema for the CF Miner agent.
    
    Combines state fields from shared mixins:
    - BaseAgentState: filenames, prompts, errors
    - ExtractionMixin: results, extracts  
    - DatabaseMixin: database_extracts
    
    All fields use proper LangGraph TypedDict annotations with reducers where appropriate.
    """
    pass