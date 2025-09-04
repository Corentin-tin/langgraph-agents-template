"""
Stromy - A Python library for LangGraph-based AI project initialization.

This package provides tools for creating standardized project structures,
processing documents, and managing AI workflows with LangGraph.
"""

# Import main functionality from submodules
# Note: Some imports are commented out as modules don't exist yet
# from .init import (
#     create_project_structure,
#     preload_docs,
#     ProjectConfig,
#     DocumentProcessorConfig,
#     load_config_from_file,
#     save_config_to_file
# )

# from .utils import (
#     # File operations
#     list_files_by_extension,
#     get_file_type,
#     
#     # Template processing
#     get_template_paths,
#     extract_template_variables,
#     validate_template_variables,
#     
#     # Document loading
#     load_document_with_metadata,
#     load_multiple_documents,
#     validate_document_structure,
#     configure_metadata_patterns,
# )

# from .cli import main as cli_main

# Package metadata
__version__ = "0.2.0"
__author__ = "Corentin Merle"
__email__ = "corentin.merle@hotmail.com"
__description__ = "A comprehensive library for LangGraph-based AI project initialization, document processing, and workflow management"

"""
Stromy - A Python library for LangGraph-based AI project initialization.

This package provides tools for creating standardized project structures,
processing documents, and managing AI workflows with LangGraph.
"""

# Package metadata
__version__ = "0.2.0"
__author__ = "Corentin Merle"
__email__ = "corentin.merle@hotmail.com"
__description__ = "A comprehensive library for LangGraph-based AI project initialization, document processing, and workflow management"

# Main public API (minimal for now)
__all__ = [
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