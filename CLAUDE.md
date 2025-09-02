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
langgraph dev
```

## Common Workflows

### Creating a New Project
```bash
# Basic project creation
stromy init --name my_project --base-folder workspaces/

# Create project with specific template
stromy init --name analysis_project --config-template issue_analysis

# Create project with custom prompts
stromy init --name my_project --prompts extraction analysis validation
```

### Processing Documents
```bash
# Process documents with OCR
stromy process-docs --input project/input_raw --output project/input_loaded --ocr --recursive

# Process without OCR
stromy process-docs --input documents/ --output processed/ --recursive
```

### Configuration Management
```bash
# Create configuration file
stromy config create --name project --output config.yaml

# Validate configuration
stromy config validate config.yaml

# View configuration details
stromy config show config.yaml
```

### Schema Visualization
```bash
# Generate interactive schema documentation
stromy visualize-schema --input db/ --output schema_docs/
```

## Available Agents

Stromy includes several pre-built LangGraph agents:

- **react_agent** - Conversational agent with tool capabilities
- **retrieval_agent** - RAG-based document retrieval agent
- **memory_agent** - Agent with persistent memory capabilities
- **new_simple_agent** - Simple template agent
- **data_enrichment_agent** - Data enrichment and processing
- **cf_miner** - Context-free document mining agent

Use `langgraph dev` to run the development server and interact with these agents.

## Agent Development

**📋 For comprehensive agent development guidelines, codebase structure, and implementation details, see [AGENT_DEVELOPMENT.md](./AGENT_DEVELOPMENT.md)**

## Important Notes

- Project uses Python 3.12+ with Pydantic 2.0+
- LangGraph integration requires `langgraph-cli[inmem]`
- Document processing depends on `u_loader` and `pypdf`
- Template files are packaged via `setuptools` configuration
- Agent graphs must export a `graph` variable for LangGraph discovery

## Project Structure

When you create a new project with `stromy init`, you get this structure:

```
my_project/
├── input_raw/              # Place your raw documents here
├── input_loaded/           # Processed documents appear here
├── intermediate_output/    # Temporary processing files
├── db/                     # Database files and indexes
├── output/                 # Final results and extractions
├── prompts/               # AI prompts (customize these)
│   ├── prompt_1/
│   │   ├── system.txt     # Define the AI's role
│   │   ├── human.txt      # User interaction template
│   │   └── response_format.py # Data structure definitions
└── config.yaml           # Project configuration
```

## Configuration Templates

Choose from these project templates:
- `config` - Basic configuration
- `issue_analysis` - Issue analysis workflows
- `media_analysis` - Media processing workflows
- `web_sourcing` - Web data collection workflows

## Resources and Documentation

- **Agent Development**: See [AGENT_DEVELOPMENT.md](./AGENT_DEVELOPMENT.md) for comprehensive development guidelines, codebase structure, and implementation patterns
- **LangGraph Documentation**: Official documentation in `@docs/LangGraph/official-docs/`

## Getting Help

- Use `stromy --help` for command overview
- Use `stromy [command] --help` for specific command details
- Check [AGENT_DEVELOPMENT.md](./AGENT_DEVELOPMENT.md) for development questions