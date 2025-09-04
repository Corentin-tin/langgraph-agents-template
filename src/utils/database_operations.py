"""
Database operations utilities for LangGraph agents.

This module provides utilities for extracting and saving data to various database formats,
commonly used in agent workflows for data persistence and processing.
"""

import logging
import os
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional

logger = logging.getLogger(__name__)



def detect_list_columns(df: pd.DataFrame) -> List[str]:
    """
    Detect columns in a DataFrame that contain list or array values.
    
    Args:
        df: DataFrame to analyze
        
    Returns:
        List of column names that contain list/array values
    """
    list_columns = []
    
    for col in df.columns:
        # Skip if column is empty
        if df[col].isna().all():
            continue
            
        # Get first non-null value for type checking
        first_valid_idx = df[col].first_valid_index()
        if first_valid_idx is None:
            continue
            
        sample_value = df[col].iloc[first_valid_idx]
        
        # Check if the value is a list, tuple, or array-like
        if isinstance(sample_value, (list, tuple)):
            list_columns.append(col)
        elif hasattr(sample_value, '__iter__') and not isinstance(sample_value, (str, dict)):
            # Check for pandas arrays or other iterable types (excluding strings and dicts)
            try:
                # Try to convert to list to see if it's truly list-like
                list(sample_value)
                list_columns.append(col)
            except (TypeError, ValueError):
                # Not a list-like structure
                continue
    
    return list_columns


def detect_dict_columns(df: pd.DataFrame) -> List[str]:
    """
    Detect columns in a DataFrame that contain dictionary values.
    
    Args:
        df: DataFrame to analyze
        
    Returns:
        List of column names that contain dict values
    """
    dict_columns = []
    
    for col in df.columns:
        # Skip if column is empty
        if df[col].isna().all():
            continue
            
        # Get first non-null value for type checking
        first_valid_idx = df[col].first_valid_index()
        if first_valid_idx is None:
            continue
            
        sample_value = df[col].iloc[first_valid_idx]
        
        # Check if the value is a dictionary
        if isinstance(sample_value, dict):
            dict_columns.append(col)
    
    return dict_columns


def normalize_column(
    df: pd.DataFrame, 
    column_name: str, 
    parent_table_name: str, 
    parent_id_column: str = "id"
) -> Tuple[pd.DataFrame, pd.DataFrame, str]:
    """
    Normalize a list column into a separate table with foreign key relationship.
    
    Args:
        df: DataFrame containing the list column
        column_name: Name of the column to normalize
        parent_table_name: Name of the parent table (for naming the new table)
        parent_id_column: Name of the parent ID column for foreign key
        
    Returns:
        Tuple of (updated_main_df, normalized_df, normalized_table_name)
    """
    normalized_table_name = f"{parent_table_name}_{column_name}"
    
    # Create the normalized records
    normalized_records = []
    
    for _, row in df.iterrows():
        list_values = row[column_name]
        parent_id = row[parent_id_column]
        
        # Handle null/empty values more carefully
        try:
            if pd.isna(list_values):
                continue
        except (ValueError, TypeError):
            # Handle cases where pd.isna fails (e.g., with lists)
            if list_values is None:
                continue
        
        if hasattr(list_values, '__len__') and len(list_values) == 0:
            continue
            
        # Handle different types of list-like objects
        if isinstance(list_values, (list, tuple)):
            items = list_values
        elif hasattr(list_values, '__iter__') and not isinstance(list_values, (str, dict)):
            items = list(list_values)
        else:
            # Single value, treat as single-item list
            items = [list_values]
        
        # Create records for each item in the list
        for item_idx, item in enumerate(items):
            record = {
                "id": len(normalized_records) + 1,  # Auto-incrementing ID
                f"{parent_table_name}_id": parent_id,  # Foreign key
                f"{column_name}_item": item,  # The actual list item
                f"{column_name}_order": item_idx,  # Preserve order
            }
                            
            normalized_records.append(record)
    
    # Create the normalized DataFrame
    normalized_df = pd.DataFrame(normalized_records) if normalized_records else pd.DataFrame()
    
    # Remove the list column from the main DataFrame
    updated_main_df = df.drop(columns=[column_name])
    
    return updated_main_df, normalized_df, normalized_table_name


def normalize_dict_column(
    df: pd.DataFrame, 
    column_name: str
) -> pd.DataFrame:
    """
    Normalize a dict column by flattening dictionary keys into separate columns.
    
    Args:
        df: DataFrame containing the dict column
        column_name: Name of the column to normalize
        
    Returns:
        Updated DataFrame with dict column flattened
    """
    # Create a copy to avoid modifying the original
    result_df = df.copy()
    
    # Collect all possible keys from all dictionaries in the column
    all_keys = set()
    for _, row in df.iterrows():
        dict_value = row[column_name]
        
        # Handle null/empty values
        try:
            if pd.isna(dict_value):
                continue
        except (ValueError, TypeError):
            if dict_value is None:
                continue
        
        if isinstance(dict_value, dict):
            all_keys.update(dict_value.keys())
    
    # Create new columns for each dictionary key
    for key in sorted(all_keys):  # Sort for consistent column ordering
        new_column_name = f"{column_name}_{key}"
        result_df[new_column_name] = None
        
        # Fill values for each row
        for idx, row in df.iterrows():
            dict_value = row[column_name]
            
            # Handle null/empty values
            try:
                if pd.isna(dict_value):
                    continue
            except (ValueError, TypeError):
                if dict_value is None:
                    continue
            
            if isinstance(dict_value, dict) and key in dict_value:
                result_df.at[idx, new_column_name] = dict_value[key]
    
    # Remove the original dict column
    result_df = result_df.drop(columns=[column_name])
    
    return result_df


def recursively_normalize_dataframe(
    df: pd.DataFrame, 
    table_name: str
) -> Dict[str, pd.DataFrame]:
    """
    Recursively normalize a DataFrame by extracting all list columns into separate tables
    and flattening all dict columns into individual columns.
    
    Args:
        df: DataFrame to normalize
        table_name: Base name for the table (used for naming normalized tables)
        
    Returns:
        Dictionary mapping table names to DataFrames
    """
    # Ensure the main table has an ID column
    if "id" not in df.columns:
        df = df.copy()
        df.insert(0, "id", range(1, len(df) + 1))
    
    all_tables = {}
    tables_to_process = [(df, table_name)]
    
    while tables_to_process:
        current_df, current_table_name = tables_to_process.pop(0)
        
        # Detect list and dict columns in current table
        list_columns = detect_list_columns(current_df)
        dict_columns = detect_dict_columns(current_df)
        
        if not list_columns and not dict_columns:
            # No more list or dict columns, add to final tables
            all_tables[current_table_name] = current_df
        else:
            # Start with current DataFrame
            working_df = current_df.copy()
            
            # First, process dict columns (flatten them into the same table)
            for dict_col in dict_columns:
                working_df = normalize_dict_column(working_df, dict_col)
            
            # Then, process list columns (extract into separate tables)
            for list_col in list_columns:
                # Normalize this column
                working_df, normalized_df, normalized_table_name = normalize_column(
                    working_df, list_col, current_table_name
                )
                
                # Add normalized table to processing queue for recursive normalization
                if not normalized_df.empty:
                    tables_to_process.append((normalized_df, normalized_table_name))
            
            # Add the main table to processing queue to check for newly created
            # nested structures in the flattened dict columns
            if dict_columns:
                tables_to_process.append((working_df, current_table_name))
            else:
                # Add the main table (now without list columns) to final tables
                all_tables[current_table_name] = working_df
    
    return all_tables


def extract_to_csv(
    data_dict: Dict[str, Dict[str, Any]], 
    output_folder: str,
    add_source_filename: bool = True,
    enable_normalization: bool = True
) -> Tuple[int, int, List[str], Optional[str]]:
    """
    Extract data to both direct and normalized CSV structures.
    
    Args:
        data_dict: Dictionary with structure {filename: {prompt_name: data, ...}, ...}
        output_folder: Base path where CSV folders will be created
        add_source_filename: Whether to add source_filename column to CSVs
        enable_normalization: Whether to create normalized tables
        
    Returns:
        Tuple of (direct_files_created, normalized_files_created, prompts_processed, error_message)
    """
    if not data_dict:
        logger.warning("No data provided to extract_to_csv")
        return 0, 0, [], None
    
    try:
        # Create base output directory
        os.makedirs(output_folder, exist_ok=True)
        
        # Create subdirectories
        direct_folder = os.path.join(output_folder, "direct_extracts_tables")
        normalized_folder = os.path.join(output_folder, "normalised_extracts_tables")
        
        os.makedirs(direct_folder, exist_ok=True)
        if enable_normalization:
            os.makedirs(normalized_folder, exist_ok=True)
        
        logger.info(f"Created output directories: {direct_folder}, {normalized_folder}")
        
        # Group data by prompt_name across all files (same as original logic)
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
        
        direct_files_created = 0
        normalized_files_created = 0
        prompts_processed = []
        
        # Process each prompt's data
        for prompt_name, records in prompt_data.items():
            if not records:  # Skip if no data
                continue
                
            try:
                # Create main DataFrame
                df = pd.DataFrame(records)
                
                # 1. Create direct extract (original behavior)
                direct_csv_path = os.path.join(direct_folder, f"{prompt_name}.csv")
                df.to_csv(direct_csv_path, index=False)
                direct_files_created += 1
                
                logger.info(f"Created direct CSV: {direct_csv_path} with {len(records)} records")
                
                # 2. Create normalized extracts (if enabled)
                if enable_normalization:
                    normalized_tables = recursively_normalize_dataframe(df, prompt_name)
                    
                    for table_name, table_df in normalized_tables.items():
                        if not table_df.empty:
                            normalized_csv_path = os.path.join(normalized_folder, f"{table_name}.csv")
                            table_df.to_csv(normalized_csv_path, index=False)
                            normalized_files_created += 1
                            
                            logger.info(f"Created normalized CSV: {normalized_csv_path} with {len(table_df)} records")
                
                prompts_processed.append(prompt_name)
                
            except Exception as e:
                error_msg = f"Failed to create CSV files for prompt '{prompt_name}': {str(e)}"
                logger.error(error_msg)
                return direct_files_created, normalized_files_created, prompts_processed, error_msg
        
        logger.info(f"Successfully created {direct_files_created} direct and {normalized_files_created} normalized CSV files")
        return direct_files_created, normalized_files_created, prompts_processed, None
        
    except Exception as e:
        error_msg = f"Failed to extract to CSV: {str(e)}"
        logger.error(error_msg)
        return 0, 0, [], error_msg


def extract_state_to_csv(
    state: Any,
    key_name: str,
    output_folder: str,
    add_source_filename: bool = True,
    enable_normalization: bool = True
) -> Tuple[int, int, List[str], Optional[str]]:
    """
    Extract data from a state object to both direct and normalized CSV files.
    
    Args:
        state: State object containing the data
        key_name: Name of the attribute in state containing the data
        output_folder: Base path where CSV folders will be created
        add_source_filename: Whether to add source_filename column to CSVs
        enable_normalization: Whether to create normalized tables
        
    Returns:
        Tuple of (direct_files_created, normalized_files_created, prompts_processed, error_message)
    """
    # Get the data from state using TypedDict access pattern
    data_dict = state.get(key_name, {})
    
    if not data_dict:
        logger.warning(f"No data found in state.{key_name}")
        return 0, 0, [], None
    
    return extract_to_csv(
        data_dict, output_folder, add_source_filename, enable_normalization
    )