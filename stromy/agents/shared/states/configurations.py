"""
Base configuration classes for Stromy agents.

This module provides base configuration TypedDict classes that can be extended by agents.
"""

from typing import List, Optional, TypedDict


class BaseAgentConfiguration(TypedDict):
    """Base configuration with common parameters used across agents."""
    # File processing parameters
    folder_path: str
    recursive: bool
    file_extensions: Optional[List[str]]
    
    # Prompt parameters
    prompt_folder: str
    
    # Model parameters
    model: str
    model_temperature: float


class ExtractionConfiguration(TypedDict):
    """Configuration mixin for extraction operations."""
    max_workers: Optional[int]


class DatabaseConfiguration(TypedDict):
    """Configuration mixin for database operations."""
    output_folder_path: Optional[str]
    key_name: Optional[str]
    enable_normalization: Optional[bool]


class StandardAgentConfiguration(BaseAgentConfiguration, ExtractionConfiguration, DatabaseConfiguration):
    """Standard configuration combining all common configurations."""
    pass