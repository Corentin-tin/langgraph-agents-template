# File Operations Utilities

This module provides utilities for file system operations, including file listing and type detection.

## Functions

### `list_files_by_extension(folder_path, file_extensions=None, recursive=False)`

Lists all files in a folder, optionally filtered by file extensions.

**Parameters:**
- `folder_path` (str): Path to the folder to search
- `file_extensions` (Optional[List[str]]): File extensions to filter by (e.g., `['txt', 'md']`)
- `recursive` (bool): Whether to search subdirectories

**Returns:** List[str] - List of file paths

**Raises:**
- `ValueError`: If folder doesn't exist or is invalid

**Example:**
```python
from stromy.utils import list_files_by_extension

# List all files
files = list_files_by_extension("/path/to/folder")

# List only Python files
py_files = list_files_by_extension("/path/to/folder", ['py'])

# Recursive search for markdown files
md_files = list_files_by_extension("/path/to/folder", ['md'], recursive=True)
```

### `get_file_type(file_path)`

Determines the type of a file from its path or URL.

**Parameters:**
- `file_path` (str): Path to the file or URL

**Returns:** str - File extension (without dot), "url", or "unknown"

**Example:**
```python
from stromy.utils import get_file_type

print(get_file_type("document.pdf"))           # "pdf"
print(get_file_type("https://example.com"))    # "url"
print(get_file_type("no_extension"))           # "unknown"
```

## Usage

```python
from stromy.utils.file_operations import list_files_by_extension, get_file_type

# Find all text files in a directory
text_files = list_files_by_extension("/docs", ["txt", "md"])

# Check file types
for file_path in text_files:
    file_type = get_file_type(file_path)
    print(f"{file_path}: {file_type}")
```

## Error Handling

All functions include proper error handling:
- Input validation for paths and parameters
- Graceful handling of missing files/directories
- Detailed error messages with context