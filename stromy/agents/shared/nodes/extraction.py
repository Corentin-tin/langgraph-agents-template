"""
Common extraction node functions for Stromy agents.

This module contains shared node functions for data extraction operations.
"""

import logging
import os
from pathlib import Path
from typing import Dict, Any
from stromy.utils.database_operations import extract_state_to_csv

logger = logging.getLogger(__name__)


def extract_to_database(state: Any, config: Dict[str, Any]) -> Dict[str, Any]:
    """Extract data from the state and save as both direct and normalized CSV files."""
    configuration = config.get("configurable", {})
    output_folder = configuration.get("output_folder", "./db")
    key_name = configuration.get("key_name", "extracts")
    enable_normalization = configuration.get("enable_normalization", True)
    visualize = configuration.get("visualize", False)
    
    logger.info(f"Starting database extraction to: {output_folder} (normalization={'enabled' if enable_normalization else 'disabled'}, visualization={'enabled' if visualize else 'disabled'})")
    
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
    
    # Generate schema visualization if requested and normalization is enabled
    visualization_generated = False
    if visualize and enable_normalization and normalized_files_created > 0:
        normalized_folder = os.path.join(output_folder, "normalised_extracts_tables")
        docs_folder = os.path.join(normalized_folder, "docs")
        
        try:
            # Try to import schema visualization utilities
            from stromy.utils.schema_visualizer import visualize_csv_schema
            
            # Check if normalized CSV files exist
            normalized_path = Path(normalized_folder)
            if normalized_path.exists() and list(normalized_path.glob("*.csv")):
                logger.info(f"Generating schema visualization for normalized tables...")
                
                # Generate visualization
                doc_path = visualize_csv_schema(
                    csv_directory=normalized_folder,
                    output_dir=docs_folder,
                    config={
                        'name': 'Database Schema',
                        'desc': 'Auto-generated schema documentation for extracted data'
                    }
                )
                
                logger.info(f"✓ Schema visualization generated: {doc_path}")
                visualization_generated = True
                
            else:
                logger.warning(f"No normalized CSV files found in {normalized_folder}, skipping visualization")
                
        except ImportError as e:
            logger.warning(f"Schema visualization dependencies not available: {e}")
            logger.info("Install with: pip install 'stromy[schema-viz]'")
        except Exception as e:
            logger.error(f"Failed to generate schema visualization: {e}")
    elif visualize and not enable_normalization:
        logger.warning("Schema visualization requires normalization to be enabled, skipping visualization")
    elif visualize and normalized_files_created == 0:
        logger.warning("No normalized files were created, skipping visualization")
    
    result = {
        "database_extracts": {
            "direct_files_created": direct_files_created,
            "normalized_files_created": normalized_files_created,
            "total_files_created": direct_files_created + normalized_files_created,
            "prompts_processed": prompts_processed,
            "output_folder": output_folder,
            "normalization_enabled": enable_normalization,
            "visualization_enabled": visualize,
            "visualization_generated": visualization_generated
        }
    }
    
    total_files = direct_files_created + normalized_files_created
    logger.info(f"Database extraction completed: {total_files} files created ({prompts_processed} prompts processed)")
    return result