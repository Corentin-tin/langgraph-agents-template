# Stromy

A comprehensive framework for developing LangGraph-based AI report and analysis generation applications with CLI tools for project scaffolding, document processing, and agent workflow management.

## Overview

Stromy is designed as a development repository for creating report and analysis generation tools. Whether you're building a media coverage analysis system, financial report generator, or any other document data-driven analysis application, Stromy provides the foundation and tools you need.

## Key Features

- 🚀 **Project Scaffolding**: Automated project structure creation with alphabetic prompt naming (a_prompt, b_prompt, etc.)
- 📄 **Document Processing**: Advanced document loading with OCR support and metadata management
- 🤖 **LangGraph Agents**: Context-Free Miner for structured document information extraction
- 🛠️ **Configuration Management**: YAML-based configuration with validation and templating
- 🖥️ **CLI Tools**: Comprehensive command-line interface with init, process-docs, and config subcommands
- 📝 **Template System**: Customizable project templates with Pydantic response schemas
- ⚙️ **Agent Integration**: Built-in LangGraph agent development with state management and tools

## Installation

```bash
pip install git+https://github.com/Corentin-tin/Stromy.git
```


## Documentation

- **[CLI Reference](docs/stromy/cli.md)**: Complete CLI documentation
- **[Agents Guide](docs/stromy/agents/)**: LangGraph agents and usage
- **[Initialization Guide](docs/stromy/init/)**: Project setup and configuration
- **[Utils Documentation](docs/stromy/utils/)**: Utility functions and processing tools
- **[LangGraph Setup](docs/LangGraph/setup.md)**: Agent development guide

## Repository Structure

```
Stromy/
  stromy/                     # Core utilities and CLI
    cli/                    # Command-line interface  
    init/                   # Project initialization tools
    utils/                  # Utility functions
    agents/                 # LangGraph-based agents
      text_miner/           # Text mining agents
        cf_miner/           # Context-free document miner
  docs/                       # Documentation
    stromy/                 # Stromy CLI documentation
    LangGraph/              # LangGraph integration guides
  workspaces/                 # Working directory
    config/                 # Configuration files
    data/                   # Sample data
    projects/               # Generated projects
  quick_start/                # Getting started examples
  langgraph.json              # LangGraph agent configuration
```

## Project Structure Created

```
project_name/
  input_raw/              # Raw input documents
  input_loaded/           # Pre-processed documents
  intermediate_output/    # Processing intermediates
  db/                     # Database and indexes
  output/                 # Final analysis results
  prompts/                # AI prompts and schemas
    a_prompt/             # First analysis prompt (alphabetic naming)
      system.txt          # System role definition
      human.txt           # Human interaction prompt
      response_format.py  # Pydantic response schemas
    b_prompt/             # Second analysis prompt
      system.txt          # System role definition
      human.txt           # Human interaction prompt
      response_format.py  # Pydantic response schemas
  prompts_variables.json  # Global prompt variables and context
  settings.yaml           # Project configuration
```

## Agent Development

- **LangGraph Integration**: Built on LangGraph for workflow orchestration
- **Modular Design**: Easy to extend with new agent types
- **State Management**: State handling for multi-step processes
- **Configuration-Driven**: Agents configured through YAML files

### Available Agents

**Context-Free Miner (`cf_miner`)**
- Document processing agent for structured information extraction
- Configurable model selection and recursive folder processing
- Built with LangGraph for workflow orchestration

### Creating New Agents

1. **Create agent directory** in `stromy/agents/`
2. **Define LangGraph workflow** with nodes and edges  
3. **Configure in `langgraph.json`**
4. **Implement state management** using TypedDict schemas
5. **Add agent tools** and utility functions

### Extending the Framework

1. **Adding New Utilities**: Extend `stromy/utils/` with new processing capabilities
2. **Creating Agent Types**: Add new agent implementations in `agents/`
3. **Custom Templates**: Modify templates in `stromy/init/templates/`
4. **CLI Extensions**: Add new subcommands to `stromy/cli/`

## Documentation

- **[CLI Reference](docs/stromy/cli.md)**: Complete CLI documentation
- **[Initialization Guide](docs/stromy/init/)**: Project setup and configuration
- **[Utils Documentation](docs/stromy/utils/)**: Utility functions and processing tools
- **[LangGraph Setup](docs/LangGraph/setup.md)**: Agent development guide

## Requirements

**Core Requirements:**
- Python 3.8+
- Pydantic 2.0+
- LangChain Core 0.1.0+

**Optional Dependencies:**
- Document Processing: `u_loader`, `pypdf`, `langchain-community`
- Configuration: `pyyaml>=6.0`
- LangGraph Integration: `langgraph-cli[inmem]`, `langchain-openai`
- Development: `pytest`, `black`, `isort`, `flake8`, `mypy`
- Documentation: `mkdocs`, `mkdocs-material`


## License

MIT License

## Author

**Corentin Merle** - [merle.corentin@yahoo.com](mailto:merle.corentin@yahoo.com)

---

*Stromy v0.2.0 - A comprehensive framework for LangGraph-based AI project development*