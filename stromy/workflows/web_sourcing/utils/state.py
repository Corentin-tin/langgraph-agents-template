"""
State definitions for Web Sourcing workflow.

This module defines the state and configuration TypedDict classes used by the web sourcing workflow.
"""

from typing import TypedDict, Optional, List, Dict, Any, Annotated
from operator import add
import logging
import yaml
from pathlib import Path

from stromy.agents.web.web_sourcing.utils.state import WebSourcingConfiguration

logger = logging.getLogger(__name__)


class WebSourcingWorkflowConfiguration(TypedDict):
    """Configuration for the web sourcing workflow."""
    settings_path: str


class FullConfiguration(WebSourcingWorkflowConfiguration, WebSourcingConfiguration):
    """Full configuration loaded from YAML settings file."""
    pass


class WebSourcingWorkflowState(TypedDict):
    """State for the web sourcing workflow."""
    # Configuration loaded from YAML
    config: Optional[FullConfiguration]
    
    # Process logger for transparency
    process_logger: Optional[Any]  # WebSourcingProcessLogger (Any to avoid circular import)
    
    # Web sourcing agent results
    web_sourcing_results: Dict[str, Any]
    
    # Workflow metadata
    completed_agents: Annotated[List[str], add]
    errors: Annotated[List[str], add]


def load_configuration_from_yaml(settings_file: str) -> FullConfiguration:
    """Load and parse configuration from YAML settings file."""
    logger.debug(f"Loading YAML configuration from: {settings_file}")
    
    try:
        with open(settings_file, 'r') as f:
            settings = yaml.safe_load(f)
        
        logger.debug(f"YAML file loaded successfully, parsing configuration sections")
        
        # Extract configuration sections
        folders = settings.get('folders', {})
        models = settings.get('models', {})
        model_params = models.get('model_parameters', {})
        agents = settings.get('agents', {})
        web_sourcing_config = agents.get('web_sourcing', {})
        search_config = web_sourcing_config.get('search_configuration', {})
        regional_config = web_sourcing_config.get('regional_configuration', {})
        url_selection_config = web_sourcing_config.get('url_selection', {})
        processing_config = web_sourcing_config.get('processing_configuration', {})
        
        # Log key configuration values
        logger.debug(f"Parsed configuration - model: {models.get('model_name', 'gpt-4o-mini')}, "
                    f"user_query: {web_sourcing_config.get('user_query', 'not set')}, "
                    f"num_queries: {search_config.get('num_search_queries', 10)}")
        
        # Resolve paths relative to settings file directory
        settings_dir = Path(settings_file).parent
        
        # Resolve output directory relative to project path
        output_dir = processing_config.get('output_directory', 'web_sources/documents')
        if not Path(output_dir).is_absolute():
            output_dir = str(settings_dir / output_dir)
        
        # Resolve prompt folder relative to project path  
        prompt_folder = folders.get('prompt_folder', 'prompts/a_prompt')
        
        # Handle cases where prompt_folder might have incorrect paths
        if prompt_folder and not Path(prompt_folder).is_absolute():
            # If it's a relative path, resolve relative to project directory
            prompt_folder = str(settings_dir / prompt_folder)
        elif not prompt_folder or not Path(prompt_folder).exists():
            # Fallback to default project structure if path doesn't exist
            default_prompt_path = settings_dir / 'prompts' / 'a_prompt'
            if default_prompt_path.exists():
                prompt_folder = str(default_prompt_path)
                logger.warning(f"Prompt folder not found at configured path, using default: {prompt_folder}")
            else:
                logger.error(f"No valid prompt folder found. Expected: {default_prompt_path}")
                raise FileNotFoundError(f"Prompt templates not found in project: {settings_dir}")
        
        config = FullConfiguration(
            # Workflow-specific fields
            settings_path=settings_file,
            
            # Core web sourcing configuration
            user_query=web_sourcing_config.get('user_query', ''),
            prompt_folder=prompt_folder,
            
            # Model parameters
            model=models.get('model_name', 'gpt-4o-mini'),
            model_temperature=model_params.get('temperature', 0.7),
            
            # Search configuration
            num_search_queries=search_config.get('num_search_queries', 10),
            max_results_per_query=search_config.get('max_results_per_query', 8),
            tavily_api_key=search_config.get('tavily_api_key'),
            
            # Regional and language configuration
            search_country=regional_config.get('search_country'),
            query_languages=regional_config.get('query_languages', ['english']),
            multilingual_queries=regional_config.get('multilingual_queries', False),
            
            # Project integration
            project_name=folders.get('project_name'),
            project_path=folders.get('project_path'),
            
            # URL selection configuration
            max_urls_to_process=url_selection_config.get('max_urls_to_process', 5),
            url_selection_strategy=url_selection_config.get('url_selection_strategy', 'diversity'),
            min_score_threshold=url_selection_config.get('min_score_threshold', 0.5),
            max_urls_per_domain=url_selection_config.get('max_urls_per_domain', 2),
            
            # Processing configuration - resolve relative to project path
            output_directory=output_dir,
            enable_markitdown_plugins=processing_config.get('enable_markitdown_plugins', False),
            markitdown_llm_model=processing_config.get('markitdown_llm_model'),
            max_conversion_workers=processing_config.get('max_conversion_workers', 3),
        )
        
        logger.info(f"Configuration loaded successfully from: {settings_file}")
        return config
        
    except FileNotFoundError:
        logger.error(f"Configuration file not found: {settings_file}")
        raise
    except yaml.YAMLError as e:
        logger.error(f"Failed to parse YAML configuration from {settings_file}: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error loading configuration from {settings_file}: {str(e)}")
        raise