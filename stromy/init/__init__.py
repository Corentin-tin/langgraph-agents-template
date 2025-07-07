"""
Stromy initialization module.

This module provides utilities for creating standardized project structures
for LangGraph-based AI applications.
"""

from .project_creator import create_project_structure
from .document_processor import preload_docs
from .config import ProjectConfig, DocumentProcessorConfig, load_config_from_file, save_config_to_file

__all__ = [
    'create_project_structure',
    'preload_docs',
    'ProjectConfig',
    'DocumentProcessorConfig',
    'load_config_from_file',
    'save_config_to_file'
]

# Version information
__version__ = '1.0.0'