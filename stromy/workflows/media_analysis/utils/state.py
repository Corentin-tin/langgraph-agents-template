from typing import TypedDict, Optional, List, Dict, Any, Annotated
from operator import add
import logging
import yaml

from stromy.agents.text_miner.cf_miner.utils.state import CFMinerConfiguration

logger = logging.getLogger(__name__)

class IssueAnalysisConfiguration(TypedDict):
    """Configuration for the issue analysis workflow."""
    settings_path: str


class FullConfiguration(IssueAnalysisConfiguration, CFMinerConfiguration):
    """Full configuration loaded from YAML settings file."""
    pass


class IssueAnalysisState(TypedDict):
    """State for the issue analysis workflow."""
    # Configuration loaded from YAML
    config: Optional[FullConfiguration]
    
    # Agent results
    cf_miner_results: Dict[str, Any]
    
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
        
        # Extract configuration for the workflow
        folders = settings.get('folders', {})
        models = settings.get('models', {})
        model_params = models.get('model_parameters', {})
        agents = settings.get('agents', {})
        cf_miner_config = agents.get('cf_miner', {})
        prompts_config = settings.get('prompts', {})
        template_variables = prompts_config.get('template_variables', {})
        
        # Log key configuration values
        logger.debug(f"Parsed configuration - model: {models.get('model_name', 'gpt-4')}, "
                    f"input: {folders.get('inputs', {}).get('input_folder', '')}, "
                    f"output: {folders.get('output', {}).get('output_folder', '')}")
        
        config = FullConfiguration(
            # Base configuration fields
            folder_path=folders.get('inputs', {}).get('input_folder', ''),
            recursive=folders.get('recursive_load', True),
            file_extensions=cf_miner_config.get('file_extensions'),
            prompt_folder=folders.get('prompt_folder', ''),
            template_variables=template_variables,
            model=models.get('model_name', 'gpt-4'),
            model_temperature=model_params.get('temperature', 0.0),
            
            # Extraction configuration fields
            max_workers=cf_miner_config.get('max_workers'),
            
            # Database configuration fields
            output_folder=folders.get('output', {}).get('output_folder', ''),
            key_name=cf_miner_config.get('key_name'),
            enable_normalization=cf_miner_config.get('enable_normalization'),
            visualize=cf_miner_config.get('visualize'),
            
            # Workflow-specific fields
            settings_path=settings_file,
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