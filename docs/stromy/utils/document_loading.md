# Document Loading Utilities

This module provides utilities for loading documents with metadata into LangChain Document objects.

## Functions

### `load_document_with_metadata(content_path, metadata_path=None, encoding='utf-8')`

Loads document content and metadata into a LangChain Document object.

**Parameters:**
- `content_path` (str): Path to the content file
- `metadata_path` (Optional[str]): Path to metadata file (auto-derived if None)
- `encoding` (str): File encoding (default: 'utf-8')

**Returns:** Document - LangChain Document object

**Raises:**
- `ValueError`: If content file doesn't exist or is invalid

**Example:**
```python
from stromy.utils import load_document_with_metadata

# Load document with auto-derived metadata
doc = load_document_with_metadata("/docs/article.md")

# Load with explicit metadata path
doc = load_document_with_metadata("/docs/article.md", "/metadata/article.json")
```

### `load_multiple_documents(content_paths, metadata_dir=None, encoding='utf-8')`

Loads multiple documents with their metadata.

**Parameters:**
- `content_paths` (List[str]): List of content file paths
- `metadata_dir` (Optional[str]): Directory containing metadata files
- `encoding` (str): File encoding (default: 'utf-8')

**Returns:** List[Document] - List of LangChain Document objects

**Example:**
```python
from stromy.utils.document_loading import load_multiple_documents

files = ["/docs/doc1.md", "/docs/doc2.md"]
documents = load_multiple_documents(files, metadata_dir="/metadata")
```

### `validate_document_structure(document)`

Validates that a document has the expected structure.

**Parameters:**
- `document` (Document): Document to validate

**Returns:** Tuple[bool, List[str]] - (is_valid, issues)

**Example:**
```python
from stromy.utils.document_loading import validate_document_structure

is_valid, issues = validate_document_structure(doc)
if not is_valid:
    print(f"Document issues: {issues}")
```

### `configure_metadata_patterns(patterns)`

Configures custom metadata path patterns for different file types.

**Parameters:**
- `patterns` (Dict[str, callable]): Mapping of file extensions to path functions

**Example:**
```python
from stromy.utils.document_loading import configure_metadata_patterns

def custom_pattern(content_path):
    return content_path.parent / "meta" / f"{content_path.stem}.json"

configure_metadata_patterns({
    '.txt': custom_pattern,
    '.pdf': custom_pattern
})
```

## Metadata Path Patterns

By default, the module uses these patterns:

- **Markdown files** (`.md`): `../json/{filename}.json`
- **Other files**: `{filename}.json` (same directory)

## Usage Example

```python
from stromy.utils.document_loading import (
    load_document_with_metadata,
    load_multiple_documents,
    validate_document_structure
)

# Load single document
doc = load_document_with_metadata("/content/article.md")

# Validate structure
is_valid, issues = validate_document_structure(doc)
if is_valid:
    print(f"Content: {doc.page_content[:100]}...")
    print(f"Metadata: {doc.metadata}")

# Load multiple documents
files = ["/content/doc1.md", "/content/doc2.md"]
documents = load_multiple_documents(files)
print(f"Loaded {len(documents)} documents")
```

## Document Structure

LangChain Documents have two main components:
- `page_content` (str): The main text content
- `metadata` (Dict): Dictionary of metadata fields

## Error Handling

- Missing content files raise `ValueError`
- Missing metadata files are handled gracefully (empty metadata)
- Invalid JSON metadata is logged as warnings
- Failed document loads are logged but don't stop batch processing

## Configuration

The module supports configurable metadata path patterns through `MetadataPathConfig`:

```python
from stromy.utils.document_loading import configure_metadata_patterns

# Custom pattern for research papers
def research_pattern(content_path):
    return content_path.parent / "research_meta" / f"{content_path.stem}.json"

configure_metadata_patterns({'.pdf': research_pattern})
```