# Stromy Init Module

The `stromy.init` module provides comprehensive tools for initializing and setting up LangGraph-based AI projects with standardized structures, document processing capabilities, and flexible configuration management.

## Overview

This module is designed to streamline the setup of AI projects by providing:

- **Project Structure Creation**: Automated generation of organized folder hierarchies
- **Document Processing**: Tools for preprocessing and loading documents into projects
- **Configuration Management**: Flexible configuration system with validation and file-based settings

## Quick Start

### Install Stromy

```bash
pip install stromy
```

### Create Your First Project

```python
from stromy.init import create_project_structure

# Create a basic AI project structure
create_project_structure(
    base_folder="./workspace",
    tree_name="my_ai_project"
)
```

This creates a complete project structure:

```
my_ai_project/
├── input_raw/              # Raw input files
├── input_loaded/           # Processed input files  
├── intermediate_output/    # Intermediate results
├── db/                     # Database files
├── output/                 # Final outputs
├── prompts/               # AI prompts and schemas
│   └── a_prompt/
│       ├── system.txt     # System prompt template
│       ├── human.txt      # Human prompt template
│       └── response_format.py # Response schemas
├── prompts_variables.json  # Global prompt variables and context
└── settings.yaml          # Project configuration
```

### Process Documents

```python
from stromy.init import preload_docs

# Process documents for your project
preload_docs(
    input_folder="./my_ai_project/input_raw",
    output_folder="./my_ai_project/input_loaded",
    recursive=True,
    do_documents=True
)
```

### Use Configuration

```python
from stromy.init import ProjectConfig

# Create advanced configuration
config = ProjectConfig(
    project_name="advanced_analysis",
    base_folder="./workspace",
    number_of_prompts=3,
    log_level="DEBUG"
)

# Validate and create project
config.validate_base_folder()
create_project_structure(
    config.base_folder,
    config.project_name,
    config.number_of_prompts
)
```

## Module Components

### Core Functions

| Function | Purpose |
|----------|---------|
| `create_project_structure()` | Creates standardized project folder structure |
| `preload_docs()` | Processes and loads documents into projects |

### Configuration Classes

| Class | Purpose |
|-------|---------|
| `ProjectConfig` | Manages project creation settings and validation |
| `DocumentProcessorConfig` | Manages document processing configuration |

### Utilities

| Function | Purpose |
|----------|---------|
| `load_config_from_file()` | Loads configuration from YAML files |
| `save_config_to_file()` | Saves configuration to YAML files |

## Common Usage Patterns

### Complete Project Setup

```python
from stromy.init import (
    create_project_structure, 
    preload_docs, 
    ProjectConfig
)

def setup_ai_project(name: str, documents_folder: str):
    """Complete AI project setup workflow."""
    
    # 1. Create project structure
    create_project_structure("./workspace", name, number_of_prompts=2)
    
    # 2. Process documents
    if documents_folder:
        preload_docs(
            input_folder=documents_folder,
            output_folder=f"./workspace/{name}/input_loaded",
            recursive=True,
            do_documents=True
        )
    
    # 3. Print next steps
    print(f"✓ Project '{name}' created successfully!")
    print(f"  → Edit prompts in: ./workspace/{name}/prompts/")
    print(f"  → Configure settings: ./workspace/{name}/settings.yaml")
    print(f"  → Add documents to: ./workspace/{name}/input_raw/")

# Usage
setup_ai_project("market_research", "./documents")
```

### Configuration-Driven Setup

```python
# config.yaml
"""
project_name: "financial_analysis"
base_folder: "./projects"
number_of_prompts: 3
base_directories:
  - "input_raw"
  - "input_loaded"
  - "output"
  - "intermediate_output"
  - "db"
  - "reports"
  - "models"
log_level: "INFO"
"""

# Python script
from stromy.init import load_config_from_file, create_project_structure

# Load configuration and create project
config = load_config_from_file("config.yaml")
config.validate_base_folder()

create_project_structure(
    config.base_folder,
    config.project_name,
    config.number_of_prompts
)
```

### Batch Project Creation

```python
def create_multiple_projects(projects: list):
    """Create multiple projects from a list."""
    
    for project_info in projects:
        try:
            config = ProjectConfig(**project_info)
            config.validate_base_folder()
            
            create_project_structure(
                config.base_folder,
                config.project_name,
                config.number_of_prompts
            )
            print(f"✓ Created: {project_info['project_name']}")
            
        except Exception as e:
            print(f"✗ Failed to create {project_info['project_name']}: {e}")

# Usage
projects = [
    {"project_name": "sentiment_analysis", "number_of_prompts": 1},
    {"project_name": "document_classification", "number_of_prompts": 2},
    {"project_name": "entity_extraction", "number_of_prompts": 1}
]

create_multiple_projects(projects)
```

## Integration with LangGraph

The created project structure is optimized for LangGraph workflows:

```python
# Example LangGraph integration
from langgraph import Graph
from pathlib import Path

def setup_langgraph_project(project_name: str):
    """Setup project optimized for LangGraph."""
    
    # Create project structure
    create_project_structure("./workspace", project_name, number_of_prompts=3)
    
    project_path = Path(f"./workspace/{project_name}")
    
    # Load prompts and schemas
    schema_path = project_path / "prompts/a_prompt/Schema.py"
    system_prompt = (project_path / "prompts/a_prompt/content/system.txt").read_text()
    
    # Your LangGraph setup here
    # graph = Graph()
    # ...
    
    print(f"LangGraph project ready at: {project_path}")
```

## Best Practices

### Project Organization
- Use descriptive project names without special characters
- Organize projects in a dedicated workspace directory
- Keep raw and processed data separate
- Version control your project configurations

### Template Customization
- Modify prompt templates after project creation
- Test prompts with sample data before production
- Use consistent variable naming across templates
- Document your template modifications

### Configuration Management
- Store configurations in version control
- Use environment-specific configuration files
- Validate configurations before project creation
- Back up important configurations

### Document Processing
- Process documents in batches for large datasets
- Use appropriate processing options for your document types
- Monitor memory usage for large document collections
- Keep backups of original documents

## Error Handling

```python
from stromy.init import create_project_structure, preload_docs

def robust_project_setup(name: str, base_folder: str = "./workspace"):
    """Project setup with comprehensive error handling."""
    
    try:
        # Validate inputs
        if not name or not name.replace('_', '').replace('-', '').isalnum():
            raise ValueError("Invalid project name")
        
        # Create project
        create_project_structure(base_folder, name)
        print(f"✓ Project structure created: {base_folder}/{name}")
        
        # Optional: Process any existing documents
        input_raw = Path(base_folder) / name / "input_raw"
        if input_raw.exists() and any(input_raw.iterdir()):
            try:
                preload_docs(
                    str(input_raw),
                    str(input_raw.parent / "input_loaded"),
                    do_documents=True
                )
                print("✓ Documents processed")
            except ImportError:
                print("⚠ Document processing skipped (u_loader not available)")
        
        return True
        
    except ValueError as e:
        print(f"✗ Configuration error: {e}")
        return False
    except OSError as e:
        print(f"✗ File system error: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False

# Usage
success = robust_project_setup("my_new_project")
```

## Dependencies

### Required
- `pathlib` (Python standard library)
- `logging` (Python standard library)
- `pydantic` (for Schema.py templates)
- `langchain-core` (for document processing)

### Optional
- `u_loader` (for advanced document processing)
- `yaml` (for configuration file support)

### Installation

```bash
# Basic installation
pip install stromy

# With optional dependencies
pip install stromy[full]  # if available

# Manual optional dependencies
pip install pyyaml u_loader
```

## Module Documentation

- **[Project Creator](project_creator.md)** - Detailed guide to project structure creation
- **[Document Processor](document_processor.md)** - Document processing and loading
- **[Configuration Management](config.md)** - Advanced configuration usage

## Examples and Tutorials

### Beginner Tutorial
1. Install Stromy: `pip install stromy`
2. Create your first project with `create_project_structure()`
3. Add documents to `input_raw/` folder
4. Process documents with `preload_docs()`
5. Customize prompts in `prompts/` directories
6. Configure settings in `settings.yaml`

### Advanced Usage
- Create custom project templates
- Set up environment-specific configurations
- Integrate with CI/CD pipelines
- Batch process multiple projects

## Support and Contributing

- **Issues**: Report bugs and request features
- **Documentation**: Improve documentation and examples
- **Code**: Contribute new features and improvements

## License

This module is part of the Stromy package. See the main package documentation for license information.