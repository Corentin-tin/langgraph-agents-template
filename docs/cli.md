# Stromy CLI

The Stromy Command Line Interface provides a comprehensive set of tools for creating, managing, and working with LangGraph-based AI projects. The CLI offers a modern subcommand structure with advanced features like configuration management, dry-run modes, and integrated utilities.

## Installation

```bash
pip install stromy
```

## Overview

The Stromy CLI is organized around four main subcommands:

- **`stromy init`** - Create project structures
- **`stromy process-docs`** - Process and load documents  
- **`stromy utils`** - Access utility functions
- **`stromy config`** - Manage configurations

## Global Options

| Option | Description |
|--------|-------------|
| `--verbose`, `-v` | Enable verbose output for debugging |
| `--quiet`, `-q` | Suppress non-error output |
| `--help`, `-h` | Show help information |

## Commands

### `stromy init` - Project Creation

Creates a standardized project structure with folders, templates, and configuration files.

#### Usage

```bash
stromy init --name PROJECT_NAME [OPTIONS]
```

#### Arguments

| Argument | Description | Required | Default |
|----------|-------------|----------|---------|
| `--name` | Project name (alphanumeric and underscores) | Yes | N/A |
| `--base-folder` | Base directory for project creation | No | `.` |
| `--number-of-prompts` | Number of prompt folders to create | No | 1 |
| `--config` | Load configuration from YAML file | No | N/A |
| `--save-config` | Save configuration to YAML file | No | N/A |
| `--dry-run` | Show what would be created without creating | No | False |
| `--skip-validation` | Skip configuration validation | No | False |
| `--validate` | Only validate configuration, don't create | No | False |

#### Examples

```bash
# Create a basic project
stromy init --name my_analysis_project

# Create project with multiple prompts
stromy init --name complex_analysis --number-of-prompts 3

# Create project in specific location
stromy init --name research_project --base-folder ./workspace

# Create from configuration file
stromy init --config project_config.yaml

# Dry run to preview structure
stromy init --name test_project --dry-run

# Validate configuration without creating
stromy init --config my_config.yaml --validate

# Create and save configuration
stromy init --name new_project --save-config backup.yaml
```

#### Project Structure Created

```
project_name/
├── input_raw/              # Raw input documents
├── input_loaded/           # Processed documents  
├── intermediate_output/    # Processing intermediates
├── db/                     # Database and indexes
├── output/                 # Final results
├── prompts/               # AI prompts and schemas
│   ├── a_prompt/          # First prompt set
│   │   ├── content/       # Main analysis prompts
│   │   │   ├── system.txt # System role definition
│   │   │   └── human.txt  # Human interaction prompt
│   │   ├── context/       # Context enhancement prompts
│   │   │   ├── system.txt # Context system prompt
│   │   │   └── human.txt  # Context human prompt
│   │   └── Schema.py      # Pydantic response schemas
│   ├── b_prompt/          # Additional prompt sets (if requested)
│   └── ...
└── settings.yaml          # Project configuration
```

### `stromy process-docs` - Document Processing

Processes documents from input folders using advanced document processing capabilities.

#### Usage

```bash
stromy process-docs --input INPUT_FOLDER --output OUTPUT_FOLDER [OPTIONS]
```

#### Arguments

| Argument | Description | Required | Default |
|----------|-------------|----------|---------|
| `--input` | Input folder containing documents | Yes* | N/A |
| `--output` | Output folder for processed documents | Yes* | N/A |
| `--config` | Load configuration from YAML file | No | N/A |
| `--ocr` | Enable OCR for scanned documents | No | False |
| `--recursive` | Process subdirectories recursively | No | False |
| `--splits` | Split large documents into sections | No | False |
| `--chunks` | Create manageable document chunks | No | False |
| `--documents` | Create structured document objects | No | False |
| `--dry-run` | Show what would be processed | No | False |

*Required unless loading from config file

#### Examples

```bash
# Basic document processing
stromy process-docs --input ./raw_docs --output ./processed_docs

# Advanced processing with all features
stromy process-docs \
  --input ./documents \
  --output ./processed \
  --ocr \
  --recursive \
  --splits \
  --chunks \
  --documents

# Process using configuration
stromy process-docs --config doc_processing.yaml

# Dry run to see what would be processed
stromy process-docs --input ./docs --output ./out --dry-run --recursive

# Process documents within a project structure
stromy process-docs \
  --input ./my_project/input_raw \
  --output ./my_project/input_loaded \
  --recursive \
  --documents
```

#### Processing Options Explained

- **`--ocr`**: Extracts text from scanned PDFs and images
- **`--recursive`**: Processes all subdirectories, maintaining structure
- **`--splits`**: Divides large documents into logical sections
- **`--chunks`**: Creates smaller chunks optimized for AI processing
- **`--documents`**: Generates structured LangChain Document objects

### `stromy utils` - Utility Functions

Provides access to Stromy's utility functions through the command line.

#### Subcommands

#### `stromy utils list-files` - List Files by Extension

```bash
stromy utils list-files --folder FOLDER [OPTIONS]
```

**Arguments:**
- `--folder`: Directory to search (required)
- `--extensions`: Comma-separated file extensions (e.g., `txt,md,pdf`)
- `--recursive`: Search subdirectories recursively

**Examples:**
```bash
# List all files
stromy utils list-files --folder ./documents

# List specific file types
stromy utils list-files --folder ./data --extensions txt,md,pdf

# Recursive search
stromy utils list-files --folder ./project --extensions py,yaml --recursive
```

#### `stromy utils file-type` - Determine File Type

```bash
stromy utils file-type FILE_PATH
```

**Examples:**
```bash
stromy utils file-type document.pdf        # Output: pdf
stromy utils file-type https://example.com # Output: url
stromy utils file-type unknown_file        # Output: unknown
```

#### `stromy utils template-paths` - Get Template Paths

```bash
stromy utils template-paths --prompt-folder FOLDER [OPTIONS]
```

**Arguments:**
- `--prompt-folder`: Prompt directory (required)
- `--subfolder`: Template subfolder (default: content)

**Examples:**
```bash
stromy utils template-paths --prompt-folder ./prompts/a_prompt
stromy utils template-paths --prompt-folder ./prompts/analysis --subfolder context
```

#### `stromy utils extract-variables` - Extract Template Variables

```bash
stromy utils extract-variables --prompt-folder FOLDER [OPTIONS]
```

**Examples:**
```bash
stromy utils extract-variables --prompt-folder ./prompts/a_prompt
# Output: System variables: ['industry_of_interest', 'context']
#         Human variables: ['title', 'authors', 'page_content']
```

#### `stromy utils load-document` - Load Document with Metadata

```bash
stromy utils load-document --content-path PATH [OPTIONS]
```

**Arguments:**
- `--content-path`: Path to content file (required)
- `--metadata-path`: Path to metadata file (optional)

**Examples:**
```bash
stromy utils load-document --content-path article.md
stromy utils load-document --content-path doc.txt --metadata-path meta.json
```

### `stromy config` - Configuration Management

Manages project configurations through YAML files.

#### Subcommands

#### `stromy config create` - Create Configuration

```bash
stromy config create --name PROJECT_NAME --output CONFIG_FILE [OPTIONS]
```

**Arguments:**
- `--name`: Project name (required)
- `--output`: Output configuration file (required)
- `--base-folder`: Base directory (default: .)
- `--number-of-prompts`: Number of prompts (default: 1)

**Examples:**
```bash
stromy config create --name my_project --output config.yaml
stromy config create --name analysis --output advanced.yaml --number-of-prompts 5
```

#### `stromy config validate` - Validate Configuration

```bash
stromy config validate CONFIG_FILE
```

**Examples:**
```bash
stromy config validate project_config.yaml
```

#### `stromy config show` - Show Configuration Details

```bash
stromy config show CONFIG_FILE
```

**Examples:**
```bash
stromy config show config.yaml
# Output: Project: my_project
#         Base folder: ./workspace
#         Prompts: 3
#         Directories: 8
```

## Configuration Files

Stromy supports YAML configuration files for complex setups and reproducible project creation.

### Example Configuration

```yaml
# project_config.yaml
project_name: "market_analysis"
base_folder: "./workspace"
number_of_prompts: 3
base_directories:
  - "input_raw"
  - "input_loaded"
  - "output"
  - "intermediate_output"
  - "db"
  - "reports"
  - "models"
prompt_subdirectories:
  - "content"
  - "context"
template_directory: null
custom_templates: {}
encoding: "utf-8"
log_level: "INFO"
```

### Using Configuration Files

```bash
# Create project from configuration
stromy init --config project_config.yaml

# Process documents with configuration
stromy process-docs --config processing_config.yaml

# Validate configuration
stromy config validate project_config.yaml
```

## Workflow Examples

### Complete Project Setup

```bash
# 1. Create project structure
stromy init --name financial_analysis --number-of-prompts 2

# 2. Process documents
stromy process-docs \
  --input ./financial_analysis/input_raw \
  --output ./financial_analysis/input_loaded \
  --recursive \
  --documents

# 3. Verify template variables
stromy utils extract-variables --prompt-folder ./financial_analysis/prompts/a_prompt

# 4. List processed files
stromy utils list-files \
  --folder ./financial_analysis/input_loaded \
  --extensions txt,md \
  --recursive
```

### Configuration-Driven Workflow

```bash
# 1. Create configuration
stromy config create \
  --name complex_analysis \
  --number-of-prompts 4 \
  --output analysis_config.yaml

# 2. Validate configuration
stromy config validate analysis_config.yaml

# 3. Create project from configuration
stromy init --config analysis_config.yaml

# 4. Save final configuration for future use
stromy init --config analysis_config.yaml --save-config final_config.yaml
```

### Development Workflow

```bash
# Test project creation without creating files
stromy init --name test_project --dry-run --verbose

# Validate configuration before use
stromy config validate my_config.yaml

# Process documents with dry run first
stromy process-docs --input ./docs --output ./processed --dry-run

# Full processing after validation
stromy process-docs --input ./docs --output ./processed --recursive --documents
```

## Advanced Features

### Dry Run Mode

Use `--dry-run` to preview actions without making changes:

```bash
stromy init --name preview --dry-run
stromy process-docs --input ./docs --output ./out --dry-run
```

### Validation

Validate configurations and setups before execution:

```bash
stromy init --config config.yaml --validate
stromy config validate config.yaml
```

### Verbose Output

Get detailed information about operations:

```bash
stromy init --name debug_project --verbose
stromy process-docs --input ./docs --output ./out --verbose
```

### Quiet Mode

Suppress non-error output for scripting:

```bash
stromy init --name script_project --quiet
stromy process-docs --input ./docs --output ./out --quiet
```

## Integration with Scripts

The CLI is designed for script integration with proper exit codes:

```bash
#!/bin/bash

# Create project and check success
if stromy init --name auto_project --quiet; then
    echo "Project created successfully"
else
    echo "Project creation failed"
    exit 1
fi

# Process documents
if stromy process-docs --input ./raw --output ./processed --quiet; then
    echo "Documents processed"
else
    echo "Document processing failed"
    exit 1
fi
```

## Dependencies

### Required Dependencies
- Python 3.8+
- pathlib (standard library)
- argparse (standard library)
- logging (standard library)

### Optional Dependencies
- `u_loader` - For advanced document processing
- `pyyaml` - For configuration file support

### Installing Optional Dependencies

```bash
# Install with all optional dependencies
pip install stromy[full]  # if available

# Install manually
pip install pyyaml u_loader
```

## Troubleshooting

### Common Issues

#### Missing Dependencies

**Error:** `ImportError: u_loader.DocumentProcessor not available`
```bash
# Solution: Install u_loader
pip install u_loader
```

#### Permission Errors

**Error:** `OSError: Cannot write to base folder`
```bash
# Check permissions
ls -la /path/to/folder

# Fix permissions
chmod 755 /path/to/folder
```

#### Configuration Errors

**Error:** `ValueError: Base folder does not exist`
```bash
# Create the base folder first
mkdir -p /path/to/base/folder

# Or use current directory
stromy init --name project --base-folder .
```

### Debug Mode

Enable verbose output for debugging:

```bash
stromy init --name debug --verbose
stromy process-docs --input ./docs --output ./out --verbose
```

### Validation

Always validate configurations before use:

```bash
stromy config validate config.yaml
stromy init --config config.yaml --validate
```

## Migration from Old CLI

If you were using the old separate commands:

### Old Commands → New Commands

```bash
# Old
stromy-init --name project --number_of_prompts 3
# New  
stromy init --name project --number-of-prompts 3

# Old
stromy-preload --input ./docs --output ./processed --ocr --recursive
# New
stromy process-docs --input ./docs --output ./processed --ocr --recursive
```

### New Features Available

- Configuration file support
- Dry-run modes
- Comprehensive validation
- Utility function access
- Modern help system
- Better error handling

## Getting Help

### Built-in Help

```bash
stromy --help                    # Main help
stromy init --help              # Init command help  
stromy process-docs --help      # Document processing help
stromy utils --help             # Utils help
stromy config --help            # Config help
```

### Examples

Each command includes examples in its help output:

```bash
stromy --help
# Shows examples like:
#   stromy init --name my_project --number-of-prompts 3
#   stromy process-docs --input ./docs --output ./processed --recursive
```

## Best Practices

### Project Organization
- Use descriptive project names
- Create projects in a dedicated workspace directory
- Use configuration files for complex setups
- Always validate before execution in production

### Document Processing
- Start with dry-run mode for large document sets
- Use appropriate processing options for your document types
- Monitor memory usage for large collections
- Keep backups of original documents

### Configuration Management
- Version control your configuration files
- Use environment-specific configurations
- Validate configurations before use
- Document your custom settings

### CLI Usage
- Use `--verbose` for debugging issues
- Use `--quiet` for scripting
- Use `--dry-run` to preview changes
- Check exit codes in scripts