# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Stromy is a comprehensive framework for developing LangGraph-based AI report and analysis generation applications. It provides CLI tools for project scaffolding, document processing, and agent workflow management.

## Key Components

**Core Architecture:**
- `stromy/cli/` - Command-line interface with subcommands for `init`, `process-docs`, and `config`
- `stromy/init/` - Project structure creation and configuration management
- `stromy/utils/` - Utility functions for document loading, file operations, and template processing
- `stromy/agents/` - LangGraph-based AI agents for analytical workflows
- `workspaces/` - Working directory for projects and configurations

**Main Entry Point:**
- CLI command: `stromy` (defined in `stromy/cli/cli.py`)
- Python entry point: `stromy.cli.cli:main`

## Common Development Commands

### Installation and Setup
```bash
# Install in development mode
pip install -e .

# Install with all optional dependencies
pip install -e .[full]

# Install specific feature sets
pip install -e .[document-processing,config,langgraph]
```

### Testing
```bash
# Test CLI commands
stromy --help
stromy init --help
stromy process-docs --help
stromy config --help
```

### LangGraph Agent Development
```bash
# Run LangGraph development server (from project root)
langgraph up

# Build agent
langgraph build

# Test agent configuration
langgraph test

# Development commands for specific agents
cd stromy/agents/text_miner/
python cf_miner.py  # Run agent directly
```

## Architecture Details

### CLI Structure
The CLI uses argparse with subcommands:
- `cmd_init()` - Creates project structures using `ProjectConfig`
- `cmd_process_docs()` - Processes documents using `DocumentProcessorConfig`
- `cmd_config()` - Manages YAML configuration files

### Project Creation Flow
1. `ProjectConfig` validates inputs and templates
2. `create_project_structure()` creates directory tree
3. Templates from `stromy/init/templates/` are copied to project
4. Settings.yaml and prompt schemas are configured

### Document Processing
- `document_loading.py` handles metadata-aware document loading
- `MetadataPathConfig` manages metadata file location patterns
- Supports OCR and recursive processing via `preload_docs()`

### Agent Integration
- Agents are LangGraph workflows in `stromy/agents/` directory
- Root `langgraph.json` configures graph definitions and dependencies
- **Shared Components**: Common functionality is available in `stromy/agents/shared/`
  - `stromy/agents/shared/states/` - Base state classes and configuration mixins
  - `stromy/agents/shared/nodes/` - Common node functions (initialization, extraction, processing)
  - `stromy/agents/shared/tools/` - Shared tool implementations
  - `stromy/agents/shared/templates/` - Agent templates for creating new agents
- **Agent-Specific**: Each agent has its own `utils/` directory for customizations
- State management through typed dataclasses inheriting from shared base classes
- Agent nodes can import shared functions or define custom ones
- Tools implemented in agent-specific `utils/tools.py`
- Configuration via TypedDict schemas extending shared base configurations

## Development Patterns

### Configuration Management
- Use `ProjectConfig` and `DocumentProcessorConfig` dataclasses
- YAML files for persistent configuration
- Validation methods for input checking

### Error Handling
- Comprehensive logging throughout (`logging.getLogger(__name__)`)
- Graceful error handling with user-friendly messages
- Dry-run modes for testing operations

### Template System
- Templates in `stromy/init/templates/`
- Dynamic prompt generation based on `number_of_prompts`
- Alphabetic naming (a_prompt, b_prompt, etc.)

### Agent Development Patterns
- **Inherit from Shared Components**: Use `StandardAgentState` and `StandardAgentConfiguration` as base classes
- **Reuse Common Nodes**: Import shared node functions from `stromy.agents.shared.nodes`
- **Extend When Needed**: Add agent-specific state fields, configuration parameters, and custom nodes
- **Use Agent Templates**: Copy and modify the template in `stromy/agents/shared/templates/new_agent_template/`
- **Common Node Functions Available**:
  - `initialize_files_list` - Initialize file list from configuration
  - `initialize_prompt_template` - Load prompts from folder
  - `extract_to_database` - Save results to CSV files
- **Agent-Specific Functions** (example in CF Miner):
  - `extract_from_documents` - Process documents with LLM (CF Miner specific)
  - `process_single_file_prompt` - Process single file-prompt combination (CF Miner specific)

## Important Notes

- Project uses Python 3.8+ with Pydantic 2.0+
- LangGraph integration requires `langgraph-cli[inmem]`
- Document processing depends on `u_loader` and `pypdf`
- Template files are packaged via `setuptools` configuration
- Agent graphs must export a `graph` variable for LangGraph discovery

## File Structure Conventions

**Project Templates:**
```
project_name/
├── input_raw/              # Raw documents
├── input_loaded/           # Processed documents
├── intermediate_output/    # Processing intermediates
├── db/                     # Database and indexes
├── output/                 # Final results
├── prompts/               # AI prompts and schemas
│   ├── a_prompt/          # First prompt set
│   │   ├── system.txt     # System role definition
│   │   ├── human.txt      # Human interaction prompt
│   │   └── response_format.py # Pydantic response schemas
│   ├── b_prompt/          # Additional prompt sets
│   │   ├── system.txt     # System role definition
│   │   ├── human.txt      # Human interaction prompt
│   │   └── response_format.py # Pydantic response schemas
├── prompts_variables.json  # Global prompt variables and context
└── settings.yaml          # Project configuration
```

**Agent Structure:**
```
stromy/agents/
├── shared/                 # Shared components across agents
│   ├── states/            # Base state classes and mixins
│   │   ├── base.py        # BaseAgentState, ExtractionMixin, DatabaseMixin
│   │   └── configurations.py # Base configuration classes
│   ├── nodes/             # Common node functions
│   │   ├── initialization.py # initialize_files_list, initialize_prompt_template
│   │   └── extraction.py  # extract_to_database
│   ├── tools/             # Shared tool implementations
│   └── templates/         # Agent templates for creating new agents
│       └── new_agent_template/ # Template structure
└── agent_name/            # Specific agent implementation
    ├── agent_module.py    # Main agent implementation
    ├── utils/             # Agent utilities
    │   ├── __init__.py
    │   ├── nodes.py       # Agent nodes (imports shared + custom)
    │   ├── state.py       # State management (inherits from shared)
    │   └── tools.py       # Agent tools
    └── __init__.py
```

## Resources and Documentation

- You can use this folder `@docs/LangGraph/official-docs/` for official LangGraph documentation

## Development Environment

- For development we use a conda env named stromy_dev (stromy otherwise but first propose the stromy_dev env)

- Use `source ~/miniconda3/etc/profile.d/conda.sh && conda activate stromy_dev` to activate the development environment before running commands