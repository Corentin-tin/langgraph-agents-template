# LangGraph Agents Template Repository

A comprehensive template repository for developing LangGraph-based AI agents with Chainlit web interface integration. This repository provides working examples of 5 different agent patterns that you can use as starting points for your own agent development projects.

## Overview

This template repository is designed to help developers quickly start building LangGraph-based AI agents. Whether you're creating conversational agents, RAG systems, memory-enabled chatbots, or data processing agents, this repository provides battle-tested templates and patterns to accelerate your development.

## Key Features

- 🤖 **Agent Templates**: 5 ready-to-use LangGraph agent templates covering common patterns
- 🌐 **Chainlit Integration**: Complete web interface framework for agent interaction
- 🔧 **Modular Design**: Clean, extensible architecture for easy customization
- � **Comprehensive Documentation**: Detailed guides for agent development and customization
- �️ **Development Tools**: Utilities for document processing, memory management, and data handling
- 🎯 **Best Practices**: Following LangGraph conventions and proven patterns
- 🚀 **Quick Start**: Clone, customize, and deploy your own agents quickly

## Installation

### Quick Start (Recommended)
```bash
# Clone the template repository
git clone https://github.com/Corentin-tin/langgraph-agents-template.git
cd langgraph-agents-template

# Install dependencies
uv sync --all-extras

# Set up environment variables
cp .env.template .env
# Edit .env with your API keys
```

### Alternative Installation Methods
```bash
# Install as a package for development
git clone https://github.com/Corentin-tin/langgraph-agents-template.git
cd langgraph-agents-template
uv pip install -e .[full]

# Or install specific extras only
uv pip install -e .[chainlit,document-processing]
```


## Available Agent Templates

This repository includes 5 production-ready agent templates:

### 1. **React Agent** (`react_agent`)
- **Pattern**: Tool-calling conversational agent
- **Use Case**: Multi-step reasoning with external tool access
- **Features**: Dynamic tool selection, conversation memory, error handling
- **Best For**: Customer service, research assistants, task automation

### 2. **Retrieval Agent** (`retrieval_agent`) 
- **Pattern**: RAG (Retrieval Augmented Generation)
- **Use Case**: Question answering over documents
- **Features**: Document upload, vector search, source citation
- **Best For**: Documentation Q&A, knowledge bases, research tools

### 3. **Memory Agent** (`memory_agent`)
- **Pattern**: Persistent conversation memory
- **Use Case**: Long-term conversational context
- **Features**: Fact extraction, memory updates, context retention
- **Best For**: Personal assistants, tutoring systems, ongoing projects

### 4. **Data Enrichment Agent** (`data_enrichment_agent`)
- **Pattern**: Structured data processing
- **Use Case**: Data transformation and validation
- **Features**: File processing, data cleaning, format conversion
- **Best For**: Data pipelines, content processing, data analysis

### 5. **Simple Agent** (`new_simple_agent`)
- **Pattern**: Basic conversational agent
- **Use Case**: Simple chat and information processing
- **Features**: Clean template for custom development
- **Best For**: Starting point for custom agents, prototyping

## Repository Structure

```
langgraph-agents-template/
├── README.md                              # This file
├── TEMPLATE_USAGE.md                      # Template usage guide
├── AGENT_DEVELOPMENT.md                   # Development guidelines
├── chainlit.md                           # Chainlit welcome message
├── pyproject.toml                        # Dependencies and configuration
├── langgraph.json                        # LangGraph agent definitions
├── .env.template                         # Environment variables template
├── public/                               # Static assets for web interface
│   └── icons/                           # Agent icons
├── src/
│   ├── agents/                          # Agent template implementations
│   │   └── general/                     # General-purpose agent templates
│   │       ├── react_agent/            # Tool-calling agent
│   │       ├── retrieval_agent/        # RAG-based agent
│   │       ├── memory_agent/            # Memory-enabled agent
│   │       ├── data_enrichment_agent/   # Data processing agent
│   │       └── new_simple_agent/        # Basic template agent
│   ├── chainlit_app/                    # Chainlit web interface
│   │   ├── app.py                       # Main Chainlit application
│   │   ├── agent_wrappers/              # Agent integration wrappers
│   │   ├── config/                      # Interface configuration
│   │   └── utils/                       # Web interface utilities
│   └── utils/                           # Shared utility functions
│       ├── document_loading.py          # Document processing
│       ├── database_operations.py       # Data persistence
│       ├── prompt_loader.py             # Dynamic prompt loading
│       └── template_processing.py       # Template processing
└── examples/                            # Usage examples and tutorials
```

## Quick Start Guide

### 1. Choose Your Agent Template
Browse the available templates in `src/agents/general/` and pick the one that best matches your use case.

### 2. Start the Web Interface
```bash
# Start Chainlit interface to test agents
chainlit run src/chainlit_app/app.py -w
```

### 3. Customize Your Agent
1. Copy your chosen template to a new directory
2. Modify the agent's prompts, tools, and logic
3. Update the agent configuration in `langgraph.json`
4. Test using the web interface

### 4. Build Your Application
- Integrate your agent into your application
- Use the provided utilities for common tasks
- Follow the patterns shown in the examples

## Development Workflow

### Creating a New Agent
1. **Start with a Template**: Choose the closest existing template
2. **Copy and Rename**: Create your new agent directory
3. **Customize Logic**: Modify nodes, state, and tools as needed
4. **Update Configuration**: Add your agent to `langgraph.json`
5. **Add Chainlit Wrapper**: Create a wrapper for web interface integration
6. **Test and Iterate**: Use the web interface to test your agent

### Agent Structure
Each agent follows a consistent structure:
```
agent_name/
├── __init__.py              # Agent module initialization
├── graph.py                 # LangGraph definition and workflow
└── utils/                   # Agent-specific utilities
    ├── __init__.py
    ├── context.py           # Context management
    ├── nodes.py             # Node implementations
    ├── state.py             # State schema definitions
    ├── tools.py             # Agent tools
    └── prompts/             # Prompt templates
        └── [prompt_name]/   # Individual prompt folders
            ├── system.txt   # System prompt
            ├── human.txt    # Human message template
            └── response_format.py  # Pydantic schemas
```

## Requirements

**Core Requirements:**
- Python 3.12+
- uv (for package management)
- Pydantic 2.0+
- LangGraph 0.6.6+
- Chainlit 2.7.2+

**Environment Variables:**
```bash
# Required for most agents
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# For retrieval agent
TAVILY_API_KEY=your_tavily_api_key

# Optional for advanced features
LANGCHAIN_API_KEY=your_langchain_api_key
LANGCHAIN_TRACING_V2=true
```

**Optional Dependencies (install via extras):**
- Document Processing: `uv pip install -e .[document-processing]`
- Chainlit Interface: `uv pip install -e .[chainlit]`
- Development Tools: `uv pip install -e .[dev]`
- Full Installation: `uv sync --all-extras`

## Documentation

- **[TEMPLATE_USAGE.md](TEMPLATE_USAGE.md)**: Complete guide for using this repository as a template
- **[AGENT_DEVELOPMENT.md](AGENT_DEVELOPMENT.md)**: Agent development guidelines and best practices
- **[TRACING.md](TRACING.md)**: Guide for tracing and observability (LangSmith & Arize Phoenix)
- **[Examples](examples/)**: Usage examples and tutorials

## Contributing

We welcome contributions! Please see our development guidelines:

1. **Follow Existing Patterns**: Use the established agent structure
2. **Document Your Changes**: Update relevant documentation
3. **Test Thoroughly**: Ensure agents work with Chainlit interface
4. **Keep It Generic**: Avoid business-specific logic in templates

## License

MIT License - See LICENSE file for details

## Support

- **Issues**: Report bugs and request features via GitHub Issues
- **Discussions**: Join conversations in GitHub Discussions
- **Documentation**: Check the docs/ directory for detailed guides

## Author

**Corentin Merle** - [merle.corentin@yahoo.com](mailto:merle.corentin@yahoo.com)

---

*LangGraph Agents Template v1.0.0 - A comprehensive template repository for LangGraph-based agent development*