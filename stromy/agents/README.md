# File Processing Agent with LangGraph

This agent iterates through files in a given folder and processes them using a language model. It uses the LangGraph library to create a simple state machine that processes files one by one.

## Prerequisites

Before using this agent, make sure to install the required dependencies:

```bash
pip install -r requirements.txt
```

The required packages are:
- langgraph
- langchain
- langchain-core
- langchain-openai (if using OpenAI models)
- openai

## Basic Usage

The main component is a LangGraph that processes files in a folder:

```python
from stromy.agents.src.agent.graph import invoke_graph

# Process files in a folder
results = invoke_graph(
    folder_path="path/to/documents",
    recursive=True,
    file_extensions=["txt", "pdf", "md"],
    model_temperature=0,
    prompt_template="Summarize the following document:\n\n{doc_text}"
)

# Get the results
for filename, result in results["results"]:
    print(f"File: {filename}")
    print(f"Result: {result}")
    print("---")
```

## Running the Example

An example script is provided in `example_usage.py`:

```bash
# Process files in the default sample folder
python example_usage.py

# Process files in a specific folder
python example_usage.py /path/to/folder

# Process files recursively
python example_usage.py /path/to/folder --recursive

# Filter by file extensions
python example_usage.py /path/to/folder --ext=txt,md,pdf
```

## How It Works

1. The graph initializes by collecting file paths from the specified folder.
2. For each file, it reads the content and processes it with the configured prompt.
3. Results are collected and returned as a list of (filename, result) tuples.
4. Any errors during processing are captured and returned separately.

## Configuration Options

| Parameter | Description |
| --- | --- |
| `folder_path` | Path to the folder containing files to process |
| `recursive` | Whether to include files in subfolders |
| `file_extensions` | List of file extensions to include (e.g., ["txt", "md"]) |
| `model_temperature` | Temperature for the LLM (0-1) |
| `prompt_template` | Template string with {doc_text} placeholder |

## Customizing Processing Logic

To customize how files are processed, modify the `process_document` function in `graph.py`. You can integrate any language model or processing pipeline by updating this function.
