# Project Creator

The `project_creator` module provides functionality for creating standardized project structures for LangGraph-based AI applications.

## Overview

This module creates organized folder hierarchies with predefined directories for inputs, outputs, prompts, and configuration files, making it easy to start new AI projects with a consistent structure.

## Functions

### `create_project_structure(base_folder, tree_name, number_of_prompts=1)`

Creates a structured project folder tree with prompts and templates.

**Parameters:**
- `base_folder` (str): The base directory where the project will be created
- `tree_name` (str): The name of the root folder for the project
- `number_of_prompts` (int): The number of prompt folders to create (default: 1)

**Raises:**
- `ValueError`: If base_folder doesn't exist or tree_name is invalid
- `OSError`: If folder creation fails due to permissions or disk space

**Returns:** None

## Project Structure

The function creates the following directory structure:

```
project_name/
   input_raw/              # Raw input files
   input_loaded/           # Processed input files
   intermediate_output/    # Intermediate processing results
   db/                     # Database files
   output/                 # Final output files
   prompts/               # AI prompts and schemas
      a_prompt/          # First prompt (a, b, c... for multiple)
         system.txt     # System prompt template
         human.txt      # Human prompt template
         response_format.py # Pydantic schemas for responses
      b_prompt/          # Additional prompts (if requested)
         system.txt     # System prompt template
         human.txt      # Human prompt template
         response_format.py # Pydantic schemas for responses
   prompts_variables.json  # Global prompt variables and context
   settings.yaml          # Project configuration
```

## Usage Examples

### Basic Usage

```python
from stromy.init import create_project_structure

# Create a simple project with one prompt
create_project_structure(
    base_folder="./projects",
    tree_name="my_ai_project"
)
```

### Multiple Prompts

```python
# Create project with multiple prompt templates
create_project_structure(
    base_folder="./projects",
    tree_name="complex_analysis",
    number_of_prompts=3  # Creates a_prompt, b_prompt, c_prompt
)
```

### With Configuration

```python
from stromy.init import create_project_structure, ProjectConfig

# Using configuration object for more control
config = ProjectConfig(
    project_name="research_project",
    base_folder="./workspace",
    number_of_prompts=2
)

# Validate configuration
config.validate_base_folder()
config.validate_templates()

# Create project
create_project_structure(
    config.base_folder,
    config.project_name,
    config.number_of_prompts
)
```

## Template Files

### System Prompts (`system.txt`)
Contains the main system prompt with role definition and instructions for the AI assistant.

### Human Prompts (`human.txt`)  
Contains the human-facing prompt template with variable placeholders like `{industry_of_interest}`, `{context_summary}`, etc.

### Response Format Files (`response_format.py`)
Pydantic model definitions for structured AI responses.

### Prompt Variables (`prompts_variables.json`)
Global variables and context shared across all prompts, containing industry-specific information and project context.

### Settings (`settings.yaml`)
Project configuration including processing settings, template variables, and advanced options.

## Template Variables

Templates support variable substitution using `{variable_name}` syntax:

- `{industry_of_interest}` - Target industry or domain
- `{context_summary}` - Current context information  
- `{authors}` - Document authors
- `{title}` - Document title
- `{page_content}` - Main content to analyze

## Best Practices

### Project Organization
- Use descriptive project names that reflect the AI task
- Keep projects in a dedicated workspace directory
- Use multiple prompts for complex workflows

### Template Customization
- Modify templates after creation to match your specific use case
- Test prompts with sample data before production use
- Version control your customized templates

### Error Handling
```python
try:
    create_project_structure("./projects", "my_project")
    print("Project created successfully!")
except ValueError as e:
    print(f"Configuration error: {e}")
except OSError as e:
    print(f"File system error: {e}")
```

## Directory Purposes

| Directory | Purpose |
|-----------|---------|
| `input_raw/` | Store original, unprocessed input files |
| `input_loaded/` | Store preprocessed, cleaned input data |
| `intermediate_output/` | Store intermediate processing results |
| `db/` | Store database files, indexes, embeddings |
| `output/` | Store final results and generated content |
| `prompts/*/` | AI prompts and response format definitions |

## Integration with LangGraph

This structure is designed to work seamlessly with LangGraph workflows:

1. **Input Processing**: Raw files → Loaded files → Intermediate results
2. **Prompt Management**: Organized prompts for different workflow stages  
3. **Schema Validation**: Pydantic models ensure consistent outputs
4. **Configuration**: Centralized settings for the entire pipeline

## Troubleshooting

### Common Issues

**Permission Denied**
```python
# Ensure you have write permissions to the base folder
import os
print(f"Can write: {os.access('./projects', os.W_OK)}")
```

**Template Files Missing**
- Templates are automatically copied from the package installation
- If missing, check that stromy was installed correctly

**Invalid Project Names**
- Avoid special characters in project names
- Use alphanumeric characters and underscores

### Validation

```python
from pathlib import Path

def validate_project_structure(project_path):
    """Validate that project was created correctly."""
    path = Path(project_path)
    
    required_dirs = [
        'input_raw', 'input_loaded', 'output', 
        'intermediate_output', 'db', 'prompts'
    ]
    
    for dir_name in required_dirs:
        if not (path / dir_name).exists():
            print(f"Missing directory: {dir_name}")
            return False
    
    print("Project structure is valid!")
    return True

# Usage
validate_project_structure("./projects/my_project")
```

## See Also

- [Configuration Management](config.md) - Managing project settings
- [Document Processor](document_processor.md) - Processing input documents
- [Prompt Loader](../utils/prompt_loader.md) - Loading and using prompts