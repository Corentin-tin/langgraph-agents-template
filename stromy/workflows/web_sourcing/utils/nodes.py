"""
Workflow nodes for Web Sourcing workflow.

This module contains the node functions used by the web sourcing workflow.
"""

import logging
from typing import Dict, Any
from pathlib import Path
from .state import WebSourcingWorkflowState, load_configuration_from_yaml
from .process_logger import WebSourcingProcessLogger
from stromy.agents.web.web_sourcing.web_sourcing import web_sourcing

logger = logging.getLogger(__name__)


def load_settings_node(state: WebSourcingWorkflowState, config: Dict[str, Any]) -> WebSourcingWorkflowState:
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
        
        # Initialize process logger
        project_path = Path(full_config.get("settings_path", "")).parent
        process_logger = WebSourcingProcessLogger(str(project_path))
        state["process_logger"] = process_logger
        
        # Log initial configuration
        process_logger.log_user_query(
            full_config.get("user_query", ""),
            {
                "num_search_queries": full_config.get("num_search_queries", 10),
                "max_results_per_query": full_config.get("max_results_per_query", 8),
                "search_country": full_config.get("search_country"),
                "query_languages": full_config.get("query_languages", ["english"])
            }
        )
        
    except Exception as e:
        error_msg = f"Error loading settings from {settings_path or 'unknown'}: {str(e)}"
        logger.error(error_msg)
        logger.exception("Full exception details:")
        state.setdefault("errors", []).append(error_msg)
        
    return state


def run_web_sourcing_agent(state: WebSourcingWorkflowState, config: Dict[str, Any]) -> WebSourcingWorkflowState:
    """Run the Web Sourcing agent with configuration from project settings."""
    logger.debug(f"run_web_sourcing_agent called with config type: {type(config)}")
    logger.debug(f"State config: {state.get('config')}")
    
    try:
        # Check if configuration is loaded
        if not state.get("config"):
            error_msg = "Configuration not loaded in state"
            logger.error(error_msg)
            state.setdefault("errors", []).append(error_msg)
            return state
            
        # Configure the Web Sourcing agent with settings from the loaded config
        config_data = state["config"]
        web_sourcing_config = {
            "configurable": {
                # Core web sourcing configuration
                "user_query": config_data["user_query"],
                "prompt_folder": config_data["prompt_folder"],
                
                # Model parameters
                "model": config_data["model"],
                "model_temperature": config_data["model_temperature"],
                
                # Search configuration
                "num_search_queries": config_data["num_search_queries"],
                "max_results_per_query": config_data["max_results_per_query"],
                "tavily_api_key": config_data.get("tavily_api_key"),
                
                # Regional and language configuration
                "search_country": config_data.get("search_country"),
                "query_languages": config_data["query_languages"],
                "multilingual_queries": config_data["multilingual_queries"],
                
                # Project integration
                "project_name": config_data.get("project_name"),
                "project_path": config_data.get("project_path"),
                
                # URL selection configuration
                "max_urls_to_process": config_data["max_urls_to_process"],
                "url_selection_strategy": config_data["url_selection_strategy"],
                "min_score_threshold": config_data.get("min_score_threshold", 0.5),
                "max_urls_per_domain": config_data.get("max_urls_per_domain", 2),
                
                # Processing configuration
                "output_directory": config_data.get("output_directory"),
                "enable_markitdown_plugins": config_data["enable_markitdown_plugins"],
                "markitdown_llm_model": config_data.get("markitdown_llm_model"),
                "max_conversion_workers": config_data["max_conversion_workers"],
            }
        }
        
        # Run the Web Sourcing agent
        logger.info("Starting Web Sourcing agent execution")
        results = web_sourcing.invoke({}, config=web_sourcing_config)
        
        # Process logging for transparency
        process_logger = state.get("process_logger")
        if process_logger:
            # Log generated queries if available
            if "search_queries" in results:
                process_logger.log_generated_queries(results["search_queries"])
            
            # Log search results if available  
            if "search_results" in results:
                process_logger.log_search_results(results["search_results"])
            
            # Log URL selection if available
            if "selected_urls" in results:
                strategy = config_data.get("url_selection_strategy", "unknown")
                process_logger.log_url_selection(results["selected_urls"], strategy)
            
            # Log conversion results if available
            if "url_processing_results" in results:
                process_logger.log_url_conversion_results(results["url_processing_results"])
            
            # Log session completion
            process_logger.log_session_completion(results)
        
        # Update state with results
        state["web_sourcing_results"] = results
        state.setdefault("completed_agents", []).append("web_sourcing")
        logger.info("Web Sourcing agent completed successfully")
        
    except Exception as e:
        error_msg = f"Error running Web Sourcing agent: {str(e)}"
        logger.error(error_msg)
        logger.exception("Full exception details:")
        state.setdefault("errors", []).append(error_msg)
        
    return state