"""
Common extraction node functions for Stromy agents.

This module contains shared node functions for data extraction operations.
"""

import logging
from typing import Dict, Any
from stromy.utils.database_operations import extract_state_to_csv

logger = logging.getLogger(__name__)


def extract_to_database(state: Any, config: Dict[str, Any]) -> Dict[str, Any]:
    """Extract data from the state and save as both direct and normalized CSV files."""
    configuration = config.get("configurable", {})
    output_folder = configuration.get("output_folder", "./db")
    key_name = configuration.get("key_name", "extracts")
    enable_normalization = configuration.get("enable_normalization", True)
    
    logger.info(f"Starting database extraction to: {output_folder} (normalization={'enabled' if enable_normalization else 'disabled'})")
    
    # Use the enhanced utility function to extract data to both direct and normalized CSVs
    direct_files_created, normalized_files_created, prompts_processed, error_message = extract_state_to_csv(
        state=state,
        key_name=key_name,
        output_folder=output_folder,
        add_source_filename=True,
        enable_normalization=enable_normalization
    )
    
    if error_message:
        logger.error(f"Database extraction failed: {error_message}")
        return {"errors": [("database_extraction", error_message)]}
    
    result = {
        "database_extracts": {
            "direct_files_created": direct_files_created,
            "normalized_files_created": normalized_files_created,
            "total_files_created": direct_files_created + normalized_files_created,
            "prompts_processed": prompts_processed,
            "output_folder": output_folder,
            "normalization_enabled": enable_normalization
        }
    }
    
    total_files = direct_files_created + normalized_files_created
    logger.info(f"Database extraction completed: {total_files} files created ({prompts_processed} prompts processed)")
    return result