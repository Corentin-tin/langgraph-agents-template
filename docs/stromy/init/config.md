# Configuration Management

The `config` module provides comprehensive configuration management for Stromy projects, including project settings, document processing options, and template management.

## Overview

This module offers structured configuration classes, file-based configuration loading/saving, and validation utilities to manage complex project setups efficiently.

## Configuration Classes

### `ProjectConfig`

A dataclass for managing project structure creation settings.

**Attributes:**
- `project_name` (str): Name of the project
- `base_folder` (str): Base directory for project creation (default: ".")
- `number_of_prompts` (int): Number of prompt folders to create (default: 1)
- `base_directories` (List[str]): Standard project directories
- `prompt_subdirectories` (List[str]): Subdirectories within each prompt folder
- `template_directory` (Optional[str]): Custom template directory path
- `custom_templates` (Dict[str, str]): Custom template mappings
- `encoding` (str): File encoding (default: 'utf-8')
- `log_level` (str): Logging level (default: 'INFO')

**Methods:**
- `validate_base_folder()`: Validates base folder exists and is writable
- `validate_templates()`: Checks that template files exist
- `get_prompt_directories()`: Returns list of prompt directories to create
- `get_all_directories()`: Returns all directories to create
- `get_template_files()`: Returns list of template files to copy

### `DocumentProcessorConfig`

A dataclass for managing document processing settings.

**Attributes:**
- `input_folder` (str): Input documents directory
- `output_folder` (str): Output directory for processed documents
- `do_ocr` (bool): Enable OCR processing (default: False)
- `recursive` (bool): Process subdirectories recursively (default: False)
- `do_splits` (bool): Split large documents (default: False)
- `do_chunks` (bool): Create document chunks (default: False)
- `do_documents` (bool): Create document objects (default: False)
- `encoding` (str): File encoding (default: 'utf-8')

## Usage Examples

### Basic Project Configuration

```python
from stromy.init import ProjectConfig, create_project_structure

# Create basic configuration
config = ProjectConfig(
    project_name="my_analysis_project",
    base_folder="./workspace",
    number_of_prompts=2
)

# Validate configuration
config.validate_base_folder()
config.validate_templates()

# Create project with configuration
create_project_structure(
    config.base_folder,
    config.project_name,
    config.number_of_prompts
)
```

### Advanced Configuration

```python
# Advanced project configuration
config = ProjectConfig(
    project_name="complex_ai_pipeline",
    base_folder="/home/user/projects",
    number_of_prompts=3,
    base_directories=[
        'input_raw',
        'input_loaded', 
        'output',
        'intermediate_output',
        'db',
        'models',  # Custom directory
        'exports'  # Custom directory
    ],
    template_directory="/custom/templates",
    custom_templates={
        'analysis.py': '/custom/templates/analysis_template.py'
    },
    log_level='DEBUG'
)

# Use configuration properties
print(f"Project will be created at: {config.root_path}")
print(f"Templates from: {config.templates_path}")
print(f"Total directories: {len(config.get_all_directories())}")
```

### Document Processing Configuration

```python
from stromy.init import DocumentProcessorConfig, preload_docs

# Create processing configuration
doc_config = DocumentProcessorConfig(
    input_folder="./documents/raw",
    output_folder="./documents/processed",
    do_ocr=True,
    recursive=True,
    do_chunks=True,
    do_documents=True
)

# Validate configuration
doc_config.validate()

# Use configuration for processing
processor = preload_docs(
    doc_config.input_folder,
    doc_config.output_folder,
    do_ocr=doc_config.do_ocr,
    recursive=doc_config.recursive,
    do_chunks=doc_config.do_chunks,
    do_documents=doc_config.do_documents
)
```

## Configuration Files

### Loading Configuration from YAML

```python
from stromy.init import load_config_from_file

# Load configuration from YAML file
config = load_config_from_file("project_config.yaml")

# Use loaded configuration
create_project_structure(
    config.base_folder,
    config.project_name,
    config.number_of_prompts
)
```

**Example YAML configuration:**

```yaml
# project_config.yaml
project_name: "market_analysis"
base_folder: "./workspace"
number_of_prompts: 2
base_directories:
  - "input_raw"
  - "input_loaded"
  - "output"
  - "intermediate_output"
  - "db"
  - "reports"
prompt_subdirectories:
  - "content"
  - "context"
template_directory: null
custom_templates: {}
encoding: "utf-8"
log_level: "INFO"
```

### Saving Configuration

```python
from stromy.init import ProjectConfig, save_config_to_file

# Create configuration
config = ProjectConfig(
    project_name="research_project",
    base_folder="./research",
    number_of_prompts=3,
    log_level="DEBUG"
)

# Save to file
save_config_to_file(config, "research_config.yaml")
```

## Configuration Validation

### Project Configuration Validation

```python
def validate_full_config(config: ProjectConfig):
    """Comprehensive configuration validation."""
    
    try:
        # Validate base folder
        config.validate_base_folder()
        print(" Base folder is valid")
        
        # Validate templates
        config.validate_templates()
        print(" Templates are available")
        
        # Check project name
        if not config.project_name.replace('_', '').replace('-', '').isalnum():
            print("  Project name contains special characters")
        
        # Validate prompt count
        if config.number_of_prompts > 26:
            print("  Large number of prompts (>26) may cause naming issues")
        
        print("Configuration validation passed!")
        return True
        
    except (ValueError, OSError) as e:
        print(f" Configuration error: {e}")
        return False

# Usage
config = ProjectConfig(project_name="test", base_folder="./workspace")
is_valid = validate_full_config(config)
```

### Document Processing Validation

```python
def validate_document_config(config: DocumentProcessorConfig):
    """Validate document processing configuration."""
    
    try:
        config.validate()
        
        # Additional checks
        if config.do_ocr and not config.do_documents:
            print("  OCR enabled but documents disabled - consider enabling do_documents")
        
        if config.do_chunks and not config.do_splits:
            print("  Chunking enabled but splitting disabled - may be inefficient")
        
        # Check folder sizes
        input_size = sum(f.stat().st_size for f in config.input_path.rglob('*') if f.is_file())
        print(f"Input folder size: {input_size / (1024*1024):.1f} MB")
        
        return True
        
    except Exception as e:
        print(f"Document config error: {e}")
        return False
```

## Custom Configuration Patterns

### Environment-Specific Configurations

```python
import os
from stromy.init import ProjectConfig

def create_env_config(environment: str) -> ProjectConfig:
    """Create configuration based on environment."""
    
    base_configs = {
        'development': {
            'base_folder': './dev_workspace',
            'log_level': 'DEBUG',
            'number_of_prompts': 1
        },
        'staging': {
            'base_folder': './staging_workspace',
            'log_level': 'INFO', 
            'number_of_prompts': 2
        },
        'production': {
            'base_folder': '/opt/stromy/workspace',
            'log_level': 'WARNING',
            'number_of_prompts': 3
        }
    }
    
    if environment not in base_configs:
        raise ValueError(f"Unknown environment: {environment}")
    
    # Override with environment variables
    config_dict = base_configs[environment].copy()
    config_dict.update({
        'project_name': os.getenv('STROMY_PROJECT_NAME', f'project_{environment}'),
        'base_folder': os.getenv('STROMY_BASE_FOLDER', config_dict['base_folder']),
    })
    
    return ProjectConfig(**config_dict)

# Usage
env = os.getenv('ENVIRONMENT', 'development')
config = create_env_config(env)
```

### Template Configuration

```python
from pathlib import Path

def setup_custom_templates(config: ProjectConfig, template_source: str):
    """Setup custom templates for a project."""
    
    template_source_path = Path(template_source)
    if not template_source_path.exists():
        raise ValueError(f"Template source not found: {template_source}")
    
    # Update configuration with custom templates
    custom_templates = {}
    
    for template_file in template_source_path.rglob('*.txt'):
        relative_path = template_file.relative_to(template_source_path)
        custom_templates[str(relative_path)] = str(template_file)
    
    config.custom_templates.update(custom_templates)
    config.template_directory = str(template_source_path)
    
    return config

# Usage
config = ProjectConfig(project_name="custom_project")
config = setup_custom_templates(config, "./my_custom_templates")
```

## Configuration Utilities

### Configuration Merging

```python
def merge_configs(base_config: ProjectConfig, override_config: dict) -> ProjectConfig:
    """Merge base configuration with overrides."""
    
    base_dict = base_config.to_dict()
    base_dict.update(override_config)
    
    return ProjectConfig.from_dict(base_dict)

# Usage
base = ProjectConfig(project_name="base_project")
overrides = {
    'number_of_prompts': 5,
    'log_level': 'DEBUG'
}
merged = merge_configs(base, overrides)
```

### Configuration Backup

```python
from datetime import datetime
import shutil

def backup_config(config_file: str, backup_dir: str = "./config_backups"):
    """Create timestamped backup of configuration file."""
    
    config_path = Path(config_file)
    if not config_path.exists():
        raise ValueError(f"Config file not found: {config_file}")
    
    backup_path = Path(backup_dir)
    backup_path.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = backup_path / f"{config_path.stem}_{timestamp}{config_path.suffix}"
    
    shutil.copy2(config_path, backup_file)
    print(f"Configuration backed up to: {backup_file}")
    
    return backup_file
```

## Configuration Best Practices

### Project Configuration
- Use descriptive project names without special characters
- Validate configurations before creating projects
- Store configurations in version control
- Use environment-specific configuration files

### Template Management
- Keep custom templates in a dedicated directory
- Version control template changes
- Test templates with sample data
- Document template variable requirements

### Security Considerations
- Avoid storing sensitive data in configuration files
- Use environment variables for credentials
- Validate all configuration inputs
- Restrict file permissions on configuration files

```python
# Security example
import os
from pathlib import Path

def secure_config_setup(config_file: str):
    """Setup configuration with security considerations."""
    
    config_path = Path(config_file)
    
    # Set restrictive permissions (owner read/write only)
    if config_path.exists():
        os.chmod(config_path, 0o600)
    
    # Load with environment variable substitution
    config = load_config_from_file(config_file)
    
    # Override sensitive settings from environment
    if 'STROMY_BASE_FOLDER' in os.environ:
        config.base_folder = os.environ['STROMY_BASE_FOLDER']
    
    return config
```

## Troubleshooting

### Common Configuration Issues

**YAML Loading Error**
```python
try:
    config = load_config_from_file("config.yaml")
except yaml.YAMLError as e:
    print(f"YAML syntax error: {e}")
except FileNotFoundError:
    print("Configuration file not found")
```

**Template Validation Failure**
```python
config = ProjectConfig(project_name="test")
try:
    config.validate_templates()
except Exception as e:
    print(f"Template issue: {e}")
    # Create minimal configuration or use defaults
```

**Path Resolution Issues**
```python
from pathlib import Path

def resolve_config_paths(config: ProjectConfig):
    """Resolve and validate all paths in configuration."""
    
    # Resolve relative paths
    config.base_folder = str(Path(config.base_folder).resolve())
    
    if config.template_directory:
        config.template_directory = str(Path(config.template_directory).resolve())
    
    return config
```

## See Also

- [Project Creator](project_creator.md) - Using configurations to create projects
- [Document Processor](document_processor.md) - Document processing configurations  
- [Settings Reference](../settings/) - Complete settings documentation