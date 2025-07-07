# Template Processing Utilities

This module provides utilities for working with prompt templates, including path management and variable extraction.

## Functions

### `get_template_paths(prompt_folder, subfolder="content")`

Returns paths to system and human prompt template files.

**Parameters:**
- `prompt_folder` (str): Path to the folder containing prompt templates
- `subfolder` (str): Subfolder name where templates are stored (default: "content")

**Returns:** Tuple[str, str] - (system_path, human_path)

**Raises:**
- `ValueError`: If prompt folder doesn't exist

**Example:**
```python
from stromy.utils import get_template_paths

sys_path, human_path = get_template_paths("/prompts/my_prompt")
# Returns: ("/prompts/my_prompt/content/system.txt", "/prompts/my_prompt/content/human.txt")
```

### `extract_template_variables(system_prompt_path, human_prompt_path)`

Extracts template variables from prompt template files.

**Parameters:**
- `system_prompt_path` (str): Path to system prompt template
- `human_prompt_path` (str): Path to human prompt template

**Returns:** Tuple[List[str], List[str]] - (system_variables, human_variables)

**Example:**
```python
from stromy.utils import extract_template_variables

# Template contains: "Hello {name}, your {item} is ready!"
sys_vars, human_vars = extract_template_variables("system.txt", "human.txt")
# Returns: (["name", "item"], [...])
```

### `validate_template_variables(template_content, required_variables)`

Validates that a template contains all required variables.

**Parameters:**
- `template_content` (str): Template content to validate
- `required_variables` (List[str]): List of required variable names

**Returns:** Tuple[bool, List[str]] - (is_valid, missing_variables)

**Example:**
```python
from stromy.utils.template_processing import validate_template_variables

template = "Hello {name}!"
required = ["name", "age"]

is_valid, missing = validate_template_variables(template, required)
# Returns: (False, ["age"])
```

## Template Variable Format

Template variables use curly brace syntax:
- `{variable_name}` - Simple variable
- `{user_input}` - User input placeholder
- `{context_data}` - Context data placeholder

## Usage Example

```python
from stromy.utils.template_processing import (
    get_template_paths,
    extract_template_variables,
    validate_template_variables
)

# Get template paths
sys_path, human_path = get_template_paths("/prompts/chat_prompt")

# Extract variables
sys_vars, human_vars = extract_template_variables(sys_path, human_path)

# Load and validate template
with open(sys_path, 'r') as f:
    template_content = f.read()

is_valid, missing = validate_template_variables(template_content, ["user_name", "topic"])
if not is_valid:
    print(f"Missing variables: {missing}")
```

## Error Handling

- Missing template files are logged as warnings
- Invalid file paths raise `ValueError`
- Empty templates return empty variable lists
- Duplicate variables are automatically removed