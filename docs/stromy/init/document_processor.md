# Document Processor

The `document_processor` module provides functionality for processing and loading documents in Stromy projects, with optional integration with external document processing libraries.

## Overview

This module handles document preprocessing, loading, and transformation tasks commonly needed in AI workflows. It provides a clean interface for document processing while gracefully handling optional dependencies.

## Dependencies

The document processor has an **optional dependency** on `u_loader.DocumentProcessor`:

- **With u_loader**: Full document processing capabilities
- **Without u_loader**: Graceful error handling with helpful guidance

## Functions

### `preload_docs(input_folder, output_folder, **options)`

Preload documents from input folder to output folder using DocumentProcessor.

**Parameters:**
- `input_folder` (str): The folder containing input documents
- `output_folder` (str): The folder where processed documents will be saved
- `do_ocr` (bool): Whether to perform OCR on the documents (default: False)
- `recursive` (bool): Whether to process documents in subdirectories recursively (default: False)
- `do_splits` (bool): Whether to split the documents (default: False)
- `do_chunks` (bool): Whether to chunk the documents (default: False)
- `do_documents` (bool): Whether to create document objects (default: False)

**Raises:**
- `ImportError`: If u_loader.DocumentProcessor is not available
- `ValueError`: If input_folder doesn't exist or is invalid
- `OSError`: If there are issues with file operations

**Returns:** DocumentProcessor instance (if successful)

## Usage Examples

### Basic Document Processing

```python
from stromy.init import preload_docs

# Simple document processing
try:
    processor = preload_docs(
        input_folder="./my_project/input_raw",
        output_folder="./my_project/input_loaded"
    )
    print("Documents processed successfully!")
except ImportError:
    print("u_loader not available. Install with: pip install u_loader")
```

### Advanced Processing Options

```python
# Process documents with OCR and chunking
processor = preload_docs(
    input_folder="./documents/raw",
    output_folder="./documents/processed",
    do_ocr=True,           # Enable OCR for scanned documents
    recursive=True,        # Process subdirectories
    do_splits=True,        # Split large documents
    do_chunks=True,        # Create document chunks
    do_documents=True      # Generate document objects
)
```

### Integration with Project Structure

```python
from stromy.init import create_project_structure, preload_docs

# Create project and process documents
create_project_structure("./workspace", "document_analysis")

# Process documents in the created structure
preload_docs(
    input_folder="./workspace/document_analysis/input_raw",
    output_folder="./workspace/document_analysis/input_loaded",
    recursive=True,
    do_documents=True
)
```

### Using Configuration

```python
from stromy.init import DocumentProcessorConfig, preload_docs

# Create configuration
config = DocumentProcessorConfig(
    input_folder="./data/raw",
    output_folder="./data/processed",
    do_ocr=True,
    recursive=True,
    do_documents=True
)

# Validate configuration
config.validate()

# Process with configuration
processor = preload_docs(
    config.input_folder,
    config.output_folder,
    do_ocr=config.do_ocr,
    recursive=config.recursive,
    do_documents=config.do_documents
)
```

## Processing Options

### OCR Processing (`do_ocr=True`)
- Extracts text from scanned documents and images
- Useful for PDFs with embedded images
- Requires additional OCR dependencies

### Recursive Processing (`recursive=True`)
- Processes all subdirectories within input folder
- Maintains directory structure in output
- Useful for organized document collections

### Document Splitting (`do_splits=True`)
- Splits large documents into smaller sections
- Helps with processing very large files
- Improves memory efficiency

### Document Chunking (`do_chunks=True`)
- Creates smaller, manageable document chunks
- Optimizes for downstream AI processing
- Enables better context management

### Document Objects (`do_documents=True`)
- Creates structured document objects
- Adds metadata and processing information
- Enables advanced document manipulation

## Error Handling

### Missing Dependencies

```python
try:
    from stromy.init import preload_docs
    
    processor = preload_docs("input/", "output/")
    
except ImportError as e:
    print(f"Missing dependency: {e}")
    print("Install u_loader with: pip install u_loader")
    # Provide alternative processing or manual instructions
```

### Invalid Paths

```python
from pathlib import Path

def safe_preload_docs(input_folder, output_folder, **kwargs):
    """Safely process documents with validation."""
    
    # Validate input folder
    input_path = Path(input_folder)
    if not input_path.exists():
        raise ValueError(f"Input folder does not exist: {input_folder}")
    
    if not input_path.is_dir():
        raise ValueError(f"Input path is not a directory: {input_folder}")
    
    # Create output folder if needed
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)
    
    try:
        return preload_docs(input_folder, output_folder, **kwargs)
    except Exception as e:
        print(f"Processing failed: {e}")
        raise
```

## Document Types Support

The document processor typically supports:

- **Text files**: `.txt`, `.md`, `.csv`
- **PDF documents**: `.pdf` (with optional OCR)
- **Office documents**: `.docx`, `.xlsx`, `.pptx`
- **Web content**: HTML files
- **Structured data**: JSON, XML, YAML

*Note: Actual support depends on u_loader configuration*

## Performance Considerations

### Large Document Collections

```python
# Process large collections efficiently
processor = preload_docs(
    input_folder="./large_dataset",
    output_folder="./processed_dataset",
    recursive=True,      # Process all subdirectories
    do_chunks=True,      # Create manageable chunks
    do_documents=False   # Skip document objects for speed
)
```

### Memory Management

```python
# For memory-constrained environments
processor = preload_docs(
    input_folder="./documents",
    output_folder="./processed",
    do_splits=True,      # Split large files
    do_chunks=True,      # Create smaller chunks
    do_ocr=False        # Skip OCR if not needed
)
```

## Integration Patterns

### Workflow Integration

```python
def document_workflow(project_path):
    """Complete document processing workflow."""
    
    project = Path(project_path)
    
    # Step 1: Process raw documents
    preload_docs(
        input_folder=str(project / "input_raw"),
        output_folder=str(project / "input_loaded"),
        recursive=True,
        do_documents=True
    )
    
    # Step 2: Further processing for AI pipeline
    # (Add your specific processing steps here)
    
    print(f"Document workflow completed for {project_path}")

# Usage
document_workflow("./my_project")
```

### Custom Processing Pipeline

```python
from pathlib import Path

def custom_document_pipeline(input_dir, output_dir, config):
    """Custom document processing with configuration."""
    
    # Validate inputs
    input_path = Path(input_dir)
    if not input_path.exists():
        raise ValueError(f"Input directory not found: {input_dir}")
    
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Process based on configuration
    processing_options = {
        'do_ocr': config.get('enable_ocr', False),
        'recursive': config.get('recursive', True),
        'do_chunks': config.get('create_chunks', True),
        'do_documents': config.get('create_objects', True)
    }
    
    try:
        processor = preload_docs(input_dir, output_dir, **processing_options)
        return processor
    except ImportError:
        print("Warning: u_loader not available. Install for full functionality.")
        return None
```

## Troubleshooting

### Common Issues

**Import Error: u_loader not found**
```bash
pip install u_loader
# or
pip install stromy[document-processing]  # if available
```

**Permission Denied**
```python
import os
from pathlib import Path

def check_permissions(folder_path):
    path = Path(folder_path)
    if path.exists():
        print(f"Read: {os.access(path, os.R_OK)}")
        print(f"Write: {os.access(path, os.W_OK)}")
    else:
        print(f"Path does not exist: {folder_path}")
```

**Large File Processing**
- Use `do_splits=True` for very large files
- Enable chunking with `do_chunks=True`
- Process in smaller batches if memory is limited

### Debug Mode

```python
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# Process with detailed logging
processor = preload_docs(
    "input/", "output/",
    recursive=True,
    do_documents=True
)
```

## Alternative Processing

If u_loader is not available, consider these alternatives:

```python
from pathlib import Path
import shutil

def simple_document_copy(input_folder, output_folder):
    """Simple document copying when full processing is unavailable."""
    
    input_path = Path(input_folder)
    output_path = Path(output_folder)
    
    output_path.mkdir(parents=True, exist_ok=True)
    
    for file_path in input_path.rglob('*'):
        if file_path.is_file():
            relative_path = file_path.relative_to(input_path)
            output_file = output_path / relative_path
            output_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file_path, output_file)
    
    print(f"Copied files from {input_folder} to {output_folder}")
```

## See Also

- [Project Creator](project_creator.md) - Creating project structures
- [Configuration Management](config.md) - Document processing configuration
- [Templates Guide](../templates/) - Template customization for document analysis