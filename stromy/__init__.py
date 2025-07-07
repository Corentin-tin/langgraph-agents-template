"""
Stromy - A Python library for LangGraph-based AI project initialization.

This package provides tools for creating standardized project structures,
processing documents, and managing AI workflows with LangGraph.
"""

# Import main functionality from submodules
from .init import (
    create_project_structure,
    preload_docs,
    ProjectConfig,
    DocumentProcessorConfig,
    load_config_from_file,
    save_config_to_file
)

from .utils import (
    # File operations
    list_files_by_extension,
    get_file_type,
    
    # Template processing
    get_template_paths,
    extract_template_variables,
    validate_template_variables,
    
    # Document loading
    load_document_with_metadata,
    load_multiple_documents,
    validate_document_structure,
    configure_metadata_patterns,
)

from .cli import main as cli_main

# Package metadata
__version__ = "0.2.0"
__author__ = "Corentin Merle"
__email__ = "corentin.merle@hotmail.com"
__description__ = "A comprehensive library for LangGraph-based AI project initialization, document processing, and workflow management"

# Main public API
__all__ = [
    # Core project functions
    'create_project_structure',
    'preload_docs',
    
    # Configuration classes
    'ProjectConfig',
    'DocumentProcessorConfig',
    'load_config_from_file',
    'save_config_to_file',
    
    # File operations
    'list_files_by_extension',
    'get_file_type',
    
    # Template processing
    'get_template_paths',
    'extract_template_variables',
    'validate_template_variables',
    
    # Document loading
    'load_document_with_metadata',
    'load_multiple_documents',
    'validate_document_structure',
    'configure_metadata_patterns',
    
    # CLI
    'cli_main',
    
    # Metadata
    '__version__',
    '__author__',
    '__email__',
    '__description__'
]


def get_version():
    """Get the package version."""
    return __version__


def get_info():
    """Get package information."""
    return {
        'name': 'stromy',
        'version': __version__,
        'description': __description__,
        'author': __author__,
        'email': __email__
    }


# Convenience functions for quick access
def init_project(name: str, base_folder: str = ".", prompts: int = 1):
    """
    Convenience function to quickly create a project.
    
    Args:
        name: Project name
        base_folder: Base directory (default: current directory)
        prompts: Number of prompt folders (default: 1)
    """
    return create_project_structure(base_folder, name, prompts)


def process_documents(input_folder: str, output_folder: str, **kwargs):
    """
    Convenience function to quickly process documents.
    
    Args:
        input_folder: Input directory
        output_folder: Output directory
        **kwargs: Additional processing options
    """
    return preload_docs(input_folder, output_folder, **kwargs)