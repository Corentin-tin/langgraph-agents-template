import json
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple

from langchain_core.documents import Document

# Initialize logger
logger = logging.getLogger(__name__)


class MetadataPathConfig:
    """Configuration for metadata path derivation patterns."""
    
    def __init__(self):
        self.patterns = {
            '.md': self._md_to_json_pattern,
            '.txt': self._same_directory_pattern,
            'default': self._same_directory_pattern
        }
    
    def _md_to_json_pattern(self, content_path: Path) -> Path:
        """Convert markdown file path to corresponding JSON metadata path."""
        return content_path.parent.parent / "json" / f"{content_path.stem}.json"
    
    def _same_directory_pattern(self, content_path: Path) -> Path:
        """Generate JSON metadata path in the same directory."""
        return content_path.with_suffix('.json')
    
    def get_metadata_path(self, content_path: Path) -> Path:
        """Get metadata path based on content file extension."""
        extension = content_path.suffix.lower()
        pattern_func = self.patterns.get(extension, self.patterns['default'])
        return pattern_func(content_path)


# Global configuration instance
_metadata_config = MetadataPathConfig()


def configure_metadata_patterns(patterns: Dict[str, callable]) -> None:
    """
    Configure custom metadata path patterns.
    
    Args:
        patterns (Dict[str, callable]): Dictionary mapping file extensions to 
                                      functions that take a Path and return a Path.
    """
    global _metadata_config
    _metadata_config.patterns.update(patterns)


def load_document_with_metadata(
    content_path: str,
    metadata_path: Optional[str] = None,
    encoding: str = 'utf-8'
) -> Document:
    """
    Load document content and metadata into a Document object.

    Args:
        content_path (str): Path to the content file.
        metadata_path (Optional[str]): Path to the metadata file. If not provided,
                                        it will be derived from content_path using
                                        configured patterns.
        encoding (str): File encoding to use for reading files.

    Returns:
        Document: A Document object containing the content and metadata.
    
    Raises:
        ValueError: If content_path is invalid or doesn't exist.
    """
    if not content_path:
        raise ValueError("content_path cannot be empty")
    
    content_file = Path(content_path)
    
    if not content_file.exists():
        raise ValueError(f"Content file does not exist: {content_path}")
    
    if not content_file.is_file():
        raise ValueError(f"Content path is not a file: {content_path}")
    
    try:
        # Read content
        content = content_file.read_text(encoding=encoding)
        logger.debug(f"Loaded content from {content_path} ({len(content)} characters)")
        
        # Determine metadata path
        if metadata_path is None:
            metadata_file = _metadata_config.get_metadata_path(content_file)
        else:
            metadata_file = Path(metadata_path)
        
        # Load metadata
        metadata = _load_metadata(metadata_file, encoding)
        
        # Create and return document
        document = Document(page_content=content, metadata=metadata)
        logger.debug(f"Created document with {len(metadata)} metadata fields")
        
        return document
        
    except Exception as e:
        logger.error(f"Error loading document from {content_path}: {str(e)}")
        # Return empty document in case of error
        return Document(page_content="", metadata={})


def _load_metadata(metadata_path: Path, encoding: str = 'utf-8') -> Dict:
    """
    Load metadata from a JSON file.
    
    Args:
        metadata_path (Path): Path to the metadata file.
        encoding (str): File encoding to use.
        
    Returns:
        Dict: Metadata dictionary, empty if file doesn't exist or can't be loaded.
    """
    if not metadata_path.exists():
        logger.debug(f"No metadata found at {metadata_path}")
        return {}
    
    try:
        metadata_content = metadata_path.read_text(encoding=encoding)
        metadata = json.loads(metadata_content)
        logger.debug(f"Loaded metadata from {metadata_path}")
        return metadata
        
    except json.JSONDecodeError as e:
        logger.warning(f"Invalid JSON in metadata file {metadata_path}: {str(e)}")
        return {}
    except Exception as e:
        logger.warning(f"Failed to load metadata from {metadata_path}: {str(e)}")
        return {}


def load_multiple_documents(
    content_paths: list[str],
    metadata_dir: Optional[str] = None,
    encoding: str = 'utf-8'
) -> list[Document]:
    """
    Load multiple documents with their metadata.
    
    Args:
        content_paths (list[str]): List of paths to content files.
        metadata_dir (Optional[str]): Directory containing metadata files.
                                    If None, uses configured patterns.
        encoding (str): File encoding to use.
        
    Returns:
        list[Document]: List of Document objects.
    """
    documents = []
    
    for content_path in content_paths:
        try:
            if metadata_dir:
                # Derive metadata path from content filename
                content_file = Path(content_path)
                metadata_path = str(Path(metadata_dir) / f"{content_file.stem}.json")
            else:
                metadata_path = None
            
            document = load_document_with_metadata(
                content_path=content_path,
                metadata_path=metadata_path,
                encoding=encoding
            )
            documents.append(document)
            
        except Exception as e:
            logger.error(f"Failed to load document {content_path}: {str(e)}")
            # Continue with other documents
            continue
    
    logger.info(f"Loaded {len(documents)} documents out of {len(content_paths)} attempted")
    return documents


def validate_document_structure(document: Document) -> Tuple[bool, list[str]]:
    """
    Validate that a document has the expected structure.
    
    Args:
        document (Document): Document to validate.
        
    Returns:
        Tuple[bool, list[str]]: A tuple containing:
            - is_valid (bool): True if document structure is valid.
            - issues (list[str]): List of validation issues found.
    """
    issues = []
    
    # Check if document has content
    if not document.page_content:
        issues.append("Document has no content")
    
    # Check if metadata is a dictionary
    if not isinstance(document.metadata, dict):
        issues.append("Document metadata is not a dictionary")
    
    # Check content type
    if not isinstance(document.page_content, str):
        issues.append("Document content is not a string")
    
    is_valid = len(issues) == 0
    return is_valid, issues