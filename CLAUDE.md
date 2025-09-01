# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Stromy is a comprehensive framework for developing LangGraph-based AI report and analysis generation applications. It provides CLI tools for project scaffolding, document processing, and agent workflow management.

## Key Components

**Core Architecture:**
- `stromy/cli/` - Command-line interface with subcommands for `init`, `process-docs`, `config`, and `visualize-schema`
- `stromy/init/` - Project structure creation and configuration management
- `stromy/utils/` - Utility functions for document loading, file operations, template processing, database operations, and schema visualization
- `stromy/agents/` - Individual LangGraph-based AI agents (e.g., CF Miner)
- `stromy/workflows/` - Orchestrated multi-agent workflows (e.g., Issue Analysis)
- `workspaces/` - Working directory for projects and configurations

**Main Entry Point:**
- CLI command: `stromy` (defined in `stromy/cli/cli.py`)
- Python entry point: `stromy.cli.cli:main`

## Common Development Commands

### Installation and Setup
```bash
# Create virtual environment and install all dependencies (recommended)
uv sync --all-extras

# Install in development mode
uv pip install -e .

# Install with all optional dependencies
uv pip install -e .[full]

# Install specific feature sets
uv pip install -e .[document-processing,config,langgraph,schema-viz]

# Create virtual environment
uv venv
source .venv/bin/activate  # On Unix/macOS
# or
.venv\Scripts\activate     # On Windows
```

### Testing
```bash
# Test CLI commands
stromy --help
stromy init --help
stromy process-docs --help
stromy config --help
stromy visualize-schema --help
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
- `cmd_config()` - Manages YAML configuration files (create, validate, show)
- `cmd_visualize_schema()` - Generates interactive database schema visualizations from CSV files

### Project Creation Flow
1. `ProjectConfig` validates inputs and templates (supports `media_analysis` and `issue_analysis` project types)
2. `create_project_structure()` creates directory tree
3. Templates from `stromy/init/templates/` are copied to project:
   - Project-specific `config.yaml` (based on config template)
   - Prompt templates (system.txt, human.txt, response_format.py)
4. Template variables are managed through `config.yaml` configuration

### Document Processing
- `document_loading.py` handles metadata-aware document loading
- `MetadataPathConfig` manages metadata file location patterns
- Supports OCR and recursive processing via `preload_docs()`

### Agent and Workflow Integration
**Two-Level Architecture:**
1. **Individual Agents** (`stromy/agents/`) - Standalone LangGraph agents (e.g., CF Miner)
2. **Multi-Agent Workflows** (`stromy/workflows/`) - Orchestrated workflows using multiple agents

**LangGraph Configuration:**
- Root `langgraph.json` configures both individual agents and workflows:
  ```json
  {
    "graphs": {
      "cf_miner": "stromy.agents.text_miner.cf_miner.cf_miner:cf_miner",
      "issue_analysis": "stromy.workflows.issue_analysis.issue_analysis:issue_analysis_workflow",
      "media_analysis": "stromy.workflows.media_analysis.media_analysis:media_analysis_workflow"
    }
  }
  ```

**Shared Components**: Common functionality is available in `stromy/agents/shared/`
- `stromy/agents/shared/states/` - Base state classes (`BaseAgentState`, `ExtractionMixin`, `DatabaseMixin`)
- `stromy/agents/shared/nodes/` - Common node functions (`initialize_files_list`, `initialize_prompt_template`, `extract_to_database`)
- `stromy/agents/shared/tools/` - Shared tool implementations
- `stromy/agents/shared/templates/` - Agent templates for creating new agents

**Agent-Specific Structure**: Each agent/workflow has its own `utils/` directory:
- State management through TypedDict schemas inheriting from shared base classes
- Custom node functions in `utils/nodes.py`
- Agent-specific tools in `utils/tools.py`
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
- Project-specific configuration templates (`config/media_analysis.yaml`, `config/issue_analysis.yaml`)
- Prompt templates reuse `1_prompt` template structure for all prompt directories
- Dynamic prompt generation based on `number_of_prompts` with alphabetic naming (a_prompt, b_prompt, etc.)
- Template variables managed through `config.yaml` → `prompts.template_variables`

### Agent Development Patterns

**📋 For comprehensive agent development guidelines, see [AGENT_DEVELOPMENT.md](./AGENT_DEVELOPMENT.md)**

Key principles:
- **Inherit from Shared Components**: Use `BaseAgentState`, `ExtractionMixin`, and `DatabaseMixin` as base classes
- **Reuse Common Nodes**: Import shared node functions from `stromy.agents.shared.nodes`
- **Extend When Needed**: Add agent-specific state fields, configuration parameters, and custom nodes
- **Use Agent Templates**: Copy and modify the template in `stromy/agents/shared/templates/new_agent_template/`
- **Dynamic Prompts**: **NEVER hardcode prompts in code** - always use prompt files in `prompts/` subfolders

**Common Shared Node Functions**:
- `initialize_files_list` - Initialize file list from configuration
- `initialize_prompt_template` - Load prompts from folder with template variable support
- `extract_to_database` - Save results to CSV files

**Development Workflow**:
1. **Individual Agents**: Create in `stromy/agents/[category]/[agent_name]/`
2. **Multi-Agent Workflows**: Create in `stromy/workflows/[workflow_name]/`
3. **Register in LangGraph**: Add to `langgraph.json` graphs section

### Schema Visualization
The schema visualization system provides tools to understand and document the structure of CSV databases generated by extraction workflows using Docker tbls.

**Core Components:**
- `stromy/utils/schema_visualizer.py` - Main visualization utilities and CSV-to-SQLite conversion
- `stromy/cli/visualize_schema.py` - CLI subcommand for schema visualization

**Key Features:**
- **Schema Analysis**: Automatically detects table structures, data types, and relationships from CSV files
- **Relationship Detection**: Identifies foreign key relationships based on `{table}_id` naming conventions
- **Professional Documentation**: Uses Docker tbls to generate interactive HTML documentation with ER diagrams
- **Visual ER Diagrams**: Creates comprehensive SVG diagrams showing table relationships
- **Individual Table Docs**: Generates detailed documentation for each table with visual representations

**Generated Documentation:**
- **README.md**: Main documentation with table overview and embedded ER diagram
- **schema.svg**: Comprehensive ER diagram showing all table relationships
- **Individual table files**: Detailed .md and .svg files for each table
- **schema.json**: Structured metadata for programmatic access
- **.tbls.yml**: Configuration file with custom titles and descriptions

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
│   ├── b_prompt/          # Additional prompt sets (if number_of_prompts > 1)
│   │   ├── system.txt     # System role definition
│   │   ├── human.txt      # Human interaction prompt
│   │   └── response_format.py # Pydantic response schemas
└── config.yaml          # Project configuration (includes template_variables)
```

**Agent and Workflow Structure:**
```
stromy/
├── agents/                 # Individual agents
│   ├── shared/            # Shared components across agents
│   │   ├── states/        # Base state classes and mixins
│   │   │   ├── base.py    # BaseAgentState, ExtractionMixin, DatabaseMixin
│   │   │   └── configurations.py # Base configuration classes
│   │   ├── nodes/         # Common node functions
│   │   │   ├── initialization.py # initialize_files_list, initialize_prompt_template
│   │   │   └── extraction.py # extract_to_database
│   │   ├── tools/         # Shared tool implementations
│   │   └── templates/     # Agent templates for creating new agents
│   │       └── new_agent_template/ # Template structure
│   └── text_miner/        # Agent category
│       └── cf_miner/      # Specific agent implementation
│           ├── cf_miner.py # Main agent implementation
│           └── utils/     # Agent utilities
│               ├── __init__.py
│               ├── nodes.py    # Agent nodes (imports shared + custom)
│               ├── state.py    # State management (inherits from shared)
│               └── tools.py    # Agent tools
└── workflows/             # Multi-agent workflows
    ├── issue_analysis/    # Issue analysis workflow
    │   ├── issue_analysis.py # Main workflow orchestration
    │   └── utils/         # Workflow utilities
    │       ├── __init__.py
    │       ├── nodes.py   # Workflow nodes
    │       ├── state.py   # Workflow state management
    │       └── tools.py   # Workflow tools
    └── media_analysis/    # Media analysis workflow (if exists)
        ├── media_analysis.py
        └── utils/
```

## Resources and Documentation

- **Agent Development**: See [AGENT_DEVELOPMENT.md](./AGENT_DEVELOPMENT.md) for comprehensive guidelines on creating LangGraph agents
- **LangGraph Documentation**: Use folder `@docs/LangGraph/official-docs/` for official LangGraph documentation

## Development Environment

- **Recommended**: Use uv for fast dependency management: `uv sync --all-extras`
- **Alternative**: Use conda env named stromy_dev if preferred

- **With uv**: Use `uv sync --all-extras` to install all dependencies
- **With conda**: Use `source ~/miniconda3/etc/profile.d/conda.sh && conda activate stromy_dev` to activate the development environment before running commands