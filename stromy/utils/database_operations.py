"""
Database operations utilities for Stromy.

This module provides utilities for extracting and saving data to various database formats.
"""

import logging
import os
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional

logger = logging.getLogger(__name__)


def extract_to_csv(
    data_dict: Dict[str, Dict[str, Any]], 
    output_folder_path: str,
    add_source_filename: bool = True
) -> Tuple[int, List[str], Optional[str]]:
    """
    Extract data from a nested dictionary and save as CSV files grouped by prompt name.
    
    Args:
        data_dict: Dictionary with structure {filename: {prompt_name: data, ...}, ...}
        output_folder_path: Path where CSV files will be saved
        add_source_filename: Whether to add source_filename column to each CSV
        
    Returns:
        Tuple of (files_created, prompts_processed, error_message)
        - files_created: Number of CSV files successfully created
        - prompts_processed: List of prompt names that were processed
        - error_message: Error message if failed, None if successful
    """
    
    if not data_dict:
        logger.warning("No data provided to extract_to_csv")
        return 0, [], None
    
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_folder_path, exist_ok=True)
        logger.info(f"Ensured output directory exists: {output_folder_path}")
        
        # Group data by prompt_name across all files
        prompt_data = {}
        
        for filename, file_extracts in data_dict.items():
            for prompt_name, extracted_data in file_extracts.items():
                if extracted_data is not None:  # Skip None results (errors)
                    if prompt_name not in prompt_data:
                        prompt_data[prompt_name] = []
                    
                    # Convert Pydantic model to dictionary if needed
                    if hasattr(extracted_data, "model_dump"):
                        data_dict_row = extracted_data.model_dump()
                    elif hasattr(extracted_data, "dict"):
                        data_dict_row = extracted_data.dict()
                    else:
                        data_dict_row = extracted_data
                    
                    # Add source filename to the data if requested
                    if add_source_filename:
                        if isinstance(data_dict_row, dict):
                            data_dict_row["source_filename"] = filename
                        else:
                            # If data is not a dict, wrap it
                            data_dict_row = {
                                "data": data_dict_row,
                                "source_filename": filename
                            }
                    
                    prompt_data[prompt_name].append(data_dict_row)
        
        files_created = 0
        prompts_processed = []
        
        # Create CSV file for each prompt_name
        for prompt_name, records in prompt_data.items():
            if records:  # Only create files if we have data
                try:
                    df = pd.DataFrame(records)
                    csv_filename = f"{prompt_name}.csv"
                    csv_path = os.path.join(output_folder_path, csv_filename)
                    
                    df.to_csv(csv_path, index=False)
                    files_created += 1
                    prompts_processed.append(prompt_name)
                    
                    logger.info(f"Created CSV file: {csv_path} with {len(records)} records")
                    
                except Exception as e:
                    error_msg = f"Failed to create CSV for prompt '{prompt_name}': {str(e)}"
                    logger.error(error_msg)
                    return files_created, prompts_processed, error_msg
        
        logger.info(f"Successfully created {files_created} CSV files in {output_folder_path}")
        return files_created, prompts_processed, None
        
    except Exception as e:
        error_msg = f"Failed to extract to CSV: {str(e)}"
        logger.error(error_msg)
        return 0, [], error_msg


def extract_state_to_csv(
    state: Any,
    key_name: str,
    output_folder_path: str,
    add_source_filename: bool = True
) -> Tuple[int, List[str], Optional[str]]:
    """
    Extract data from a state object and save as CSV files.
    
    Args:
        state: State object containing the data
        key_name: Name of the attribute in state containing the data
        output_folder_path: Path where CSV files will be saved
        add_source_filename: Whether to add source_filename column to each CSV
        
    Returns:
        Tuple of (files_created, prompts_processed, error_message)
    """
    # Get the data from state using the specified key
    data_dict = getattr(state, key_name, {})
    
    if not data_dict:
        logger.warning(f"No data found in state.{key_name}")
        return 0, [], None
    
    return extract_to_csv(data_dict, output_folder_path, add_source_filename)