# Stromy CLI

The Stromy Command Line Interface provides a comprehensive set of tools for creating, managing, and working with LangGraph-based AI projects. The CLI offers a modern subcommand structure with advanced features like configuration management and dry-run modes.

The Stromy CLI is organized around three main subcommands:

- **`stromy init`** - Create project structures
- **`stromy process-docs`** - Process and load documents  
- **`stromy config`** - Manage configurations

## Installation

```bash
# Recommended: Clone and install with uv
git clone https://github.com/Corentin-tin/Stromy.git
cd Stromy
uv sync --all-extras

# Alternative: Direct install
uv pip install git+https://github.com/Corentin-tin/Stromy.git
```

## Overview

- [Global Options](#global-options)
- [Commands](#commands)
  - [`stromy init` - Project Creation](#stromy-init---project-creation)
  - [`stromy process-docs` - Document Processing](#stromy-process-docs---document-processing)
  - [`stromy config` - Configuration Management](#stromy-config---configuration-management)
- [Configuration Files](#configuration-files)
- [Workflow](#workflow)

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
# Create project with multiple prompts in specific location
stromy init --name project_name --number-of-prompts 3 --base-folder workspaces/projects

# Create from configuration file
stromy init --config project_name_config.yaml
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
│   │   ├── system.txt     # System role definition
│   │   ├── human.txt      # Human interaction prompt
│   │   └── response_format.py # Pydantic response schemas
│   ├── b_prompt/          # Additional prompt sets (if requested)
│   │   ├── system.txt     # System role definition
│   │   ├── human.txt      # Human interaction prompt
│   │   └── response_format.py # Pydantic response schemas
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
| `--dry-run` | Show what would be processed | No | False |

*Required unless loading from config file

#### Examples

```bash
# Basic document processing
stromy process-docs --input workspaces/projects/project_name/input_raw --output workspaces/projects/project_name/input_loaded

# Advanced processing with all features
stromy process-docs \
  --input workspaces/projects/project_name/input_raw \
  --output workspaces/projects/project_name/input_loaded \
  --ocr \
  --recursive \
```

#### Processing Options Explained

- **`--ocr`**: Extracts text from scanned PDFs and images
- **`--recursive`**: Processes all subdirectories, maintaining structure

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
template_directory: null
custom_templates: {}
encoding: "utf-8"
log_level: "INFO"
```

### Using Configuration Files

```bash
# Create project from configuration
stromy init --config project_config.yaml


# Validate configuration
stromy config validate project_config.yaml
```

## Workflow

### Complete Project Setup

```bash

# 1. Create project with multiple prompts in specific location
stromy init --name project_name --number-of-prompts 3 --base-folder workspaces/projects

# 2. Add raw documents to input_raw folder (manually or via script)

# 3. Process documents recursive processing
stromy process-docs \
  --input workspaces/projects/project_name/input_raw \
  --output workspaces/projects/project_name/input_loaded \
  --recursive

# 4. Verify project structure
ls -la workspaces/projects/project_name
```

### Configuration-Driven Workflow

```bash
# 1. Create configuration
stromy config create \
  --name project_name \
  --base-folder workspaces/projects \
  --number-of-prompts 4 \
  --output workspaces/config/project_name.yaml

# 2. Validate configuration
stromy config validate workspaces/config/project_name.yaml

# 3. Create project from configuration
stromy init --config workspaces/config/project_name.yaml

# 4. Process documents
stromy process-docs \
  --input workspaces/projects/project_name/input_raw \
  --output workspaces/projects/project_name/input_loaded \
  --recursive
```