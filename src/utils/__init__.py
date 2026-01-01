# This file makes the utils package available for agent development.

# Import all utilities for easy access
from .file_operations import (
    list_files_by_extension,
    get_file_type,
)

from .template_processing import (
    get_template_paths,
    extract_template_variables,
    validate_template_variables,
)

from .document_loading import (
    load_document_with_metadata,
    load_multiple_documents,
    validate_document_structure,
    configure_metadata_patterns,
)

from .url_to_markdown import (
    validate_url,
    convert_url_to_markdown,
    convert_url_to_markdown_file,
    convert_multiple_urls,
    get_safe_filename_from_url,
)

from .tracing import (
    setup_tracing,
    is_tracing_enabled,
)

# Backward compatibility imports (deprecated - use specific imports above)
from .file_operations import list_files_by_extension as list_files
from .template_processing import get_template_paths as get_prompt_paths
from .template_processing import extract_template_variables as extract_keys_from_prompt_template
from .document_loading import load_document_with_metadata as load_document

__all__ = [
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
    
    # URL to markdown processing
    'validate_url',
    'convert_url_to_markdown',
    'convert_url_to_markdown_file',
    'convert_multiple_urls',
    'get_safe_filename_from_url',

    # Tracing
    'setup_tracing',
    'is_tracing_enabled',

    # Backward compatibility (deprecated)
    'list_files',
    'get_prompt_paths',
    'extract_keys_from_prompt_template',
    'load_document',
]
