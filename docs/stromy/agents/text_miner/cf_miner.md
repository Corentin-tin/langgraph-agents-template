# Context-Free Miner (cf_miner)

The Context-Free Miner is a LangGraph-based agent designed for structured information extraction from documents. It processes documents in batches using configurable prompts and returns structured data according to predefined Pydantic schemas. The agent supports both sequential and parallel processing for optimal performance.

## Overview


<div style="display: flex; align-items: flex-start; gap: 24px;">

<img src="assets/cf_miner.png" alt="Context-Free Miner Diagram" style="width: 320px; min-width: 200px; max-width: 100%;">

<div>

The CF Miner agent follows a three-step workflow:

1. **Initialize File List**: Discovers files to process based on folder path and filters  
2. **Load Prompt Templates**: Loads system/human prompts and response schemas from prompt folders  
3. **Extract Information**: Processes each document with each prompt using a configurable LLM  

</div>
</div>

## Key Features

- **Structured Output**: Uses Pydantic models for consistent data extraction
- **Parallel Processing**: Configurable parallel execution with ThreadPoolExecutor for improved performance
- **Flexible Configuration**: Configurable file filtering, models, and temperature settings
- **Error Handling**: Robust error handling with detailed logging
- **Template Variables**: Dynamic template variable resolution with fallback system
- **Metadata Integration**: Leverages document metadata for prompt variable substitution

## Configuration

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `folder_path` | str | Path to folder containing documents to process |
| `prompt_folder` | str | Path to folder containing prompt templates |

### Optional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `recursive` | bool | `False` | Process subdirectories recursively |
| `file_extensions` | List[str] | `None` | Filter files by extensions (e.g., ["txt", "md"]) |
| `model` | str | `"gpt-4o-mini"` | OpenAI model to use for processing |
| `model_temperature` | float | `0` | LLM temperature (0-1) |
| `max_workers` | int | `1` | Number of parallel workers (1=sequential, >1=parallel) |

## Usage Examples

### Basic Usage (Sequential)

```python
from stromy.agents.text_miner.cf_miner.cf_miner import invoke_graph

# Process all files in a folder with a single prompt (sequential by default)
results = invoke_graph(
    folder_path="project/input_loaded",
    prompt_folder="project/prompts/a_prompt",
)
```

### Advanced Configuration

```python
# Process specific file types recursively with custom model and parallel processing
results = invoke_graph(
    folder_path="project/input_loaded",
    prompt_folder="project/prompts/analysis_prompt",
    recursive=True,
    file_extensions=["txt", "md", "json"],
    model="gpt-4",
    model_temperature=0.2,
    max_workers=6  # Parallel processing with 6 workers
)
```

### LangGraph CLI

```bash
# Start development server
langgraph up

# Access the agent in LangGraph Studio
# The agent is available as "cf_miner" graph
```

## Prompt Structure

The agent expects prompts in the standard Stromy format:

```
prompt_folder/
    system.txt          # System role and instructions
    human.txt           # Human message template with variables
    response_format.py  # Pydantic response schema
```

### Template Variables

The agent supports a three-tier fallback system for template variables:

1. **Document Metadata**: Values from document.metadata
2. **Prompt Variables**: Values from prompts_variables.json
3. **Empty String**: Fallback when no value is found

Special variables:
- `page_content`: Always contains the full document content

## Output Format

The agent returns a dictionary with the following structure:

```python
{
    "extracts": {
        "file1.txt": {
            "prompt_name": PydanticModel(...),
            # ... other prompts
        },
        "file2.txt": {
            "prompt_name": PydanticModel(...),
            # ... other prompts
        }
    },
    "errors": [
        ("error_type", "error_description"),
        # ... other errors
    ]
}
```