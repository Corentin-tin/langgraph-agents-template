import logging
from typing import Dict, Any
from .state import IssueAnalysisState, load_configuration_from_yaml
from stromy.agents.text_miner.cf_miner.cf_miner import cf_miner

logger = logging.getLogger(__name__)


def load_settings_node(state: IssueAnalysisState, config: Dict[str, Any]) -> IssueAnalysisState:
    """Load configuration from the settings YAML file."""
    logger.debug(f"load_settings_node called with config type: {type(config)}")
    logger.debug(f"config value: {config}")
    
    try:
        # Extract settings path from configuration
        settings_path = config.get("configurable", {}).get("settings_path")
        if not settings_path:
            error_msg = "No settings_path found in configuration"
            logger.error(error_msg)
            state.setdefault("errors", []).append(error_msg)
            return state
            
        # Load the full configuration from the YAML file
        logger.info(f"Loading configuration from: {settings_path}")
        full_config = load_configuration_from_yaml(settings_path)
        logger.debug(f"Configuration loaded successfully: {full_config}")
        
        # Store configuration in state
        state["config"] = full_config
        logger.info("Configuration loaded and stored in state")
        
    except Exception as e:
        error_msg = f"Error loading settings from {settings_path or 'unknown'}: {str(e)}"
        logger.error(error_msg)
        logger.exception("Full exception details:")
        state.setdefault("errors", []).append(error_msg)
        
    return state


def run_cf_miner_agent(state: IssueAnalysisState, config: Dict[str, Any]) -> IssueAnalysisState:
    """Run the CF Miner agent with configuration from project settings."""
    logger.debug(f"run_cf_miner_agent called with config type: {type(config)}")
    logger.debug(f"State config: {state.get('config')}")
    
    try:
        # Check if configuration is loaded
        if not state.get("config"):
            error_msg = "Configuration not loaded in state"
            logger.error(error_msg)
            state.setdefault("errors", []).append(error_msg)
            return state
            
        # Configure the CF Miner agent with settings from the loaded config
        config_data = state["config"]
        cf_miner_config = {
            "configurable": {
                "folder_path": config_data["folder_path"], 
                "recursive": config_data["recursive"],
                "file_extensions": config_data.get("file_extensions"),
                "model": config_data["model"],
                "model_temperature": config_data["model_temperature"],
                "prompt_folder": config_data["prompt_folder"],
                "max_workers": config_data.get("max_workers", 5),
                "output_folder": config_data["output_folder"],
                "key_name": config_data.get("key_name", "extracts"),
                "enable_normalization": config_data.get("enable_normalization", True),
                "visualize": config_data.get("visualize", False),
                "template_variables": config_data.get("template_variables", {})
            }
        }
        
        # Run the CF Miner agent
        logger.info("Starting CF Miner agent execution")
        results = cf_miner.invoke({}, config=cf_miner_config)
        
        # Update state with results
        state["cf_miner_results"] = results
        state.setdefault("completed_agents", []).append("cf_miner")
        logger.info("CF Miner agent completed successfully")
        
    except Exception as e:
        error_msg = f"Error running CF Miner agent: {str(e)}"
        logger.error(error_msg)
        logger.exception("Full exception details:")
        state.setdefault("errors", []).append(error_msg)
        
    return state