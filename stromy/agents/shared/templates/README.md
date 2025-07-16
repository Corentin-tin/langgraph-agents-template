# Agent Template

This directory contains a template for creating new Stromy agents that use the shared components framework.

## Template Structure

```
new_agent_template/
├── __init__.py
├── your_agent.py          # Main agent implementation
└── utils/
    ├── __init__.py
    ├── state.py           # Agent state and configuration
    ├── nodes.py           # Node functions (imports shared + custom)
    └── tools.py           # Agent-specific tools
```

## How to Use

1. Copy the `new_agent_template` directory to your desired location
2. Rename `new_agent_template` to your agent name (e.g., `my_new_agent`)
3. Rename `your_agent.py` to match your agent name (e.g., `my_new_agent.py`)
4. Update the class names and imports:
   - Replace `YourAgent` with your agent name
   - Update import statements
   - Update function names
5. Add any custom state fields, configuration parameters, nodes, or tools
6. Register your agent in the main `langgraph.json` file

## Shared Components

The template automatically imports and uses these shared components:

- **State**: `StandardAgentState` with common fields (filenames, prompts, errors, extracts, database_extracts)
- **Configuration**: `StandardAgentConfiguration` with common parameters
- **Nodes**: Common node functions (initialize_files_list, initialize_prompt_template, extract_from_documents, extract_to_database)

## Customization

- **State**: Add custom fields to `YourAgentState`
- **Configuration**: Add custom parameters to `YourAgentConfiguration`
- **Nodes**: Add custom node functions in `utils/nodes.py`
- **Tools**: Add custom tools in `utils/tools.py`
- **Workflow**: Modify the graph structure in the main agent file

## Example

See the `cf_miner` agent for a working example of how to use shared components.