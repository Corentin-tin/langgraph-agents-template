# Stromy

A comprehensive framework for developing report and analysis generation applications using LangGraph-based AI agents.

## Overview

Stromy is designed as a development repository for creating report and analysis generation tools. Whether you're building a media coverage analysis system, financial report generator, or any other document data-driven analysis application, Stromy provides the foundation and tools you need.

The framework consists of two main components:
- **Stromy Utilities** (`stromy/`): Core CLI tools and utilities for project setup, document pre-processing, and configuration management
- **LangGraph Agents** (`agents/`): Intelligent agents that perform complex analytical tasks using LangGraph

## Key Features

- 🚀 **Project Scaffolding**: Automated project structure creation with templates
- 📄 **Document Processing**: Document loading and preprocessing pipeline
- 🤖 **LangGraph Agents**: LLM-powered agents for analytical workflows
- 🛠️ **Configuration Management**: YAML-based configuration system
- 🖥️ **CLI Tools**: Command-line interface for all operations
- 📝 **Template System**: Customizable project templates and prompts

## Installation

```bash
pip install stromy # pip install git+https://github.com/Corentin-tin/Stromy.git
```

## Documentation

- **[CLI Reference](docs/stromy/cli.md)**: Complete CLI documentation
- **[Initialization Guide](docs/stromy/init/)**: Project setup and configuration
- **[Utils Documentation](docs/stromy/utils/)**: Utility functions and processing tools
- **[LangGraph Setup](docs/LangGraph/setup.md)**: Agent development guide

## Repository Structure

```
Stromy/
  stromy/                    # Core utilities and CLI
    cli/                   # Command-line interface
    init/                  # Project initialization tools
    utils/                 # Utility functions
  agents/                    # LangGraph-based agents
    text_miner/           # Text mining agent example
  docs/                      # Documentation
  workspaces/               # Working directory
    config/               # Configuration files
    data/                 # Sample data
    projects/             # Generated projects
  quick_start/              # Getting started examples
```

## Project Structure Created

```
media_coverage_analysis/
  input_raw/              # Raw input documents
  input_loaded/           # Pre-processed documents
  intermediate_output/    # Processing intermediates
  db/                     # Database and indexes
  output/                 # Final analysis results
  prompts/                # AI prompts and schemas
    1_prompt/             # First analysis prompt
      content/            # Main analysis prompts
      context/            # Context enhancement
      Schema.py           # Response schemas
    2_prompt/             # Additional prompts
    3_prompt/
  settings.yaml           # Project configuration
```

## Agent Development

- **LangGraph Integration**: Built on LangGraph for workflow orchestration
- **Modular Design**: Easy to extend with new agent types
- **State Management**: State handling for multi-step processes
- **Configuration-Driven**: Agents configured through YAML files

### Creating New Agents

1. **Create agent directory** in `agents/`
2. **Define LangGraph workflow** with nodes and edges
3. **Configure in `langgraph.json`**:

## Use Cases

- **Media Coverage Analysis**: Analyze news articles, social media posts, and media coverage
- **Financial Report Generation**: Process financial documents and generate analysis reports
- **Research Document Analysis**: Academic paper analysis and synthesis
- **Legal Document Processing**: Contract analysis and legal document review
- **Market Research**: Customer feedback analysis and market trend reports

### Extending the Framework

1. **Adding New Utilities**: Extend `stromy/utils/` with new processing capabilities
2. **Creating Agent Types**: Add new agent implementations in `agents/`
3. **Custom Templates**: Modify templates in `stromy/init/templates/`
4. **CLI Extensions**: Add new subcommands to `stromy/cli/`

### Testing

```bash
# Run tests (if available)
pytest

# Test CLI commands
stromy --help
stromy init --help
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Documentation

- **[CLI Reference](docs/stromy/cli.md)**: Complete CLI documentation
- **[Initialization Guide](docs/stromy/init/)**: Project setup and configuration
- **[Utils Documentation](docs/stromy/utils/)**: Utility functions and processing tools
- **[LangGraph Setup](docs/LangGraph/setup.md)**: Agent development guide

## Requirements

- Python 3.8+
- LangGraph
- Pydantic 2.0+
- PyYAML (for configuration)
- Additional dependencies based on use case

## License

MIT License

## Author

**Corentin Merle** - [merle.corentin@yahoo.com](mailto:merle.corentin@yahoo.com)

---

*Stromy v0.2.0 - A comprehensive framework for LangGraph-based AI project development*