# Prompt Loader

The `prompt_loader` module provides functionality for loading and structuring prompt templates from organized folder hierarchies. It creates structured BaseModel objects that can be used directly with LangChain workflows.

## Overview

This module scans folder structures containing prompt templates and dynamically loads them into typed Python objects with integrated ChatPromptTemplate instances, extracted template variables, and response format schemas.

## Classes

### `Prompt`

Individual prompt with template, keys, and response format.

**Fields:**
- `prompt_template` (ChatPromptTemplate): LangChain ChatPromptTemplate instance
- `keys` (List[str]): List of template variable names extracted from prompts
- `response_format` (Any): Pydantic BaseModel class for structured responses

## Functions

### `load_prompts_from_folder(folder_path: str) -> Dict[str, Prompt]`

Load prompts from a folder structure containing prompt subdirectories.

**Parameters:**
- `folder_path` (str): Path to folder containing prompt subdirectories

**Returns:**
- `Dict[str, Prompt]`: Dictionary mapping prompt folder names to Prompt objects

**Raises:**
- `ValueError`: If folder_path is invalid or doesn't exist

## Expected Folder Structure

The function expects the following folder structure:

```
folder_path/
├── a_prompt/
│   ├── system.txt           # System prompt template
│   ├── human.txt            # Human prompt template
│   └── response_format.py   # Pydantic BaseModel schemas
├── b_prompt/
│   ├── system.txt
│   ├── human.txt
│   └── response_format.py
└── ... (additional prompt folders)
```

## Usage Examples

### Basic Usage

```python
from stromy.utils.prompt_loader import load_prompts_from_folder

# Load prompts from a project's prompt directory
prompts = load_prompts_from_folder('workspaces/projects/my_project/prompts')

print(f"Loaded {len(prompts)} prompts")

# Access individual prompts by name
first_prompt = prompts['a_prompt']
print(f"Template variables: {first_prompt.keys}")
print(f"Response format: {first_prompt.response_format.__name__}")

# Access specific prompts directly
analysis_prompt = prompts['a_prompt']
summary_prompt = prompts['b_prompt']
```

### Using Loaded Prompts

```python
# Format a prompt with data
sample_data = {
    'industry_of_interest': 'Technology',
    'context_summary': 'Previous analysis context',
    'title': 'Tech Trends Article',
    'authors': 'John Doe',
    'page_content': 'Article content about AI trends...'
}

# Format the prompt template using a specific prompt
analysis_prompt = prompts['a_prompt']
formatted_prompt = analysis_prompt.prompt_template.format(**sample_data)
print(formatted_prompt)

# Use with LangChain
from langchain_core.output_parsers import PydanticOutputParser

parser = PydanticOutputParser(pydantic_object=analysis_prompt.response_format)
chain = analysis_prompt.prompt_template | llm | parser
```

### Integration with LangGraph Agents

```python
from stromy.utils.prompt_loader import load_prompts_from_folder

class MyAgentState(TypedDict):
    prompts: Dict[str, Prompt]
    current_prompt_name: str
    # ... other state fields

def load_prompts_node(state: MyAgentState) -> MyAgentState:
    """Load prompts for the agent workflow."""
    prompts = load_prompts_from_folder(state['prompt_folder_path'])
    return {
        **state,
        'prompts': prompts,
        'current_prompt_name': 'a_prompt'  # Default to first prompt
    }

def process_with_prompt_node(state: MyAgentState) -> MyAgentState:
    """Process data using a specific prompt."""
    current_prompt = state['prompts'][state['current_prompt_name']]
    
    # Format prompt with state data
    formatted_prompt = current_prompt.prompt_template.format(
        **state['template_variables']
    )
    
    # Process with LLM and parse response
    response = llm.invoke(formatted_prompt)
    parsed_response = current_prompt.response_format.parse_raw(response.content)
    
    return {
        **state,
        'processed_results': parsed_response
    }
```

### Iterating Through Multiple Prompts

```python
prompts = load_prompts_from_folder('prompts/')
results = []

for name, prompt in prompts.items():
    print(f"Processing with prompt '{name}':")
    print(f"  Variables needed: {prompt.keys}")
    
    # Ensure we have all required variables
    if all(key in data for key in prompt.keys):
        formatted = prompt.prompt_template.format(**data)
        # Process with LLM...
        results.append(processed_result)
    else:
        missing = [key for key in prompt.keys if key not in data]
        print(f"  Missing variables: {missing}")

# Access specific prompts by name
if 'analysis_prompt' in prompts:
    analysis_result = process_with_prompt(prompts['analysis_prompt'], data)

# Get all prompt names
available_prompts = list(prompts.keys())
print(f"Available prompts: {available_prompts}")
```

## Template Variables

Common template variables found in Stromy prompts:

- `{industry_of_interest}` - Target industry or domain
- `{context_summary}` - Current context information
- `{title}` - Document title
- `{authors}` - Document authors
- `{page_content}` - Main content to analyze

## Response Format Discovery

The loader automatically discovers Pydantic BaseModel classes in `response_format.py` files:

```python
# Example response_format.py
from pydantic import BaseModel, Field

class ArticleAnalysis(BaseModel):
    """Analysis results for article content."""
    topic: str = Field(description="Main topic of the article")
    summary: str = Field(description="Brief summary")
    key_points: list[str] = Field(description="Key points identified")
    
class ContextTracker(BaseModel):
    """Context tracking information."""
    entities: list[str] = Field(description="Entities mentioned")
    relationships: dict = Field(description="Entity relationships")
```

The loader finds the first BaseModel subclass and uses it as the response format.

## Error Handling

```python
try:
    prompts = load_prompts_from_folder('prompts/')
    print(f"Successfully loaded {len(prompts)} prompts")
except ValueError as e:
    print(f"Configuration error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")

# Validate that prompts loaded correctly
for name, prompt in prompts.items():
    if not prompt.keys:
        print(f"Warning: Prompt '{name}' has no template variables")
    if prompt.response_format == BaseModel:
        print(f"Warning: Prompt '{name}' using default BaseModel")
```

## Best Practices

### Folder Organization
- Use descriptive folder names (a_prompt, b_prompt, etc.)
- Keep related prompts in the same parent directory
- Ensure all prompt folders have the required files

### Template Design
- Use clear variable names in templates
- Test templates with sample data before production
- Include comprehensive response format schemas

### Integration Patterns
```python
# Pattern 1: Single prompt processing by name
def process_single_prompt(folder_path: str, prompt_name: str, data: dict):
    prompts = load_prompts_from_folder(folder_path)
    prompt = prompts[prompt_name]  # Direct access by name
    return prompt.prompt_template.format(**data)

# Pattern 2: Multi-stage processing
def process_multi_stage(folder_path: str, data: dict):
    prompts = load_prompts_from_folder(folder_path)
    results = {}
    
    for name, prompt in prompts.items():
        formatted = prompt.prompt_template.format(**data)
        result = llm.invoke(formatted)
        parsed = prompt.response_format.parse_raw(result.content)
        results[name] = parsed
    
    return results

# Pattern 3: Conditional prompt selection
def select_prompt_by_criteria(folder_path: str, criteria: dict):
    prompts = load_prompts_from_folder(folder_path)
    
    for name, prompt in prompts.items():
        if all(key in criteria for key in prompt.keys):
            return name, prompt
    
    raise ValueError("No suitable prompt found for criteria")

# Pattern 4: Ordered processing
def process_in_order(folder_path: str, data: dict, order: List[str]):
    prompts = load_prompts_from_folder(folder_path)
    results = []
    
    for prompt_name in order:
        if prompt_name in prompts:
            prompt = prompts[prompt_name]
            formatted = prompt.prompt_template.format(**data)
            result = llm.invoke(formatted)
            results.append((prompt_name, result))
    
    return results
```

## Performance Considerations

- Prompt loading involves file I/O and dynamic imports
- Cache loaded prompts for repeated use
- Consider lazy loading for large prompt collections

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_cached_prompts(folder_path: str) -> Dict[str, Prompt]:
    """Cache loaded prompts to avoid repeated file operations."""
    return load_prompts_from_folder(folder_path)
```

## Troubleshooting

### Common Issues

**No Prompts Loaded**
- Check folder structure matches expected format
- Ensure system.txt and human.txt files exist
- Verify folder permissions

**Missing Response Format**
- Check that response_format.py exists
- Ensure it contains a BaseModel subclass
- Verify the file is valid Python syntax

**Template Variable Errors**
- Verify variable names match between templates and data
- Check for typos in variable names
- Ensure all required variables are provided

### Debugging

```python
import logging
logging.basicConfig(level=logging.INFO)

# This will show detailed loading information
prompts = load_prompts_from_folder('prompts/')
```

## See Also

- [Project Creator](../init/project_creator.md) - Creating prompt folder structures
- [Template Processing](template_processing.md) - Working with template variables
- [LangChain ChatPromptTemplate](https://python.langchain.com/docs/modules/model_io/prompts/prompt_templates/)