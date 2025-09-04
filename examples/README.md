# Examples Directory

This directory contains usage examples and tutorials for the LangGraph Agents Template repository.

## Available Examples

### Basic Usage Examples
- `basic_agent_usage.py` - Simple examples of how to use each agent template
- `custom_agent_example.py` - Step-by-step example of creating a custom agent
- `chainlit_integration.py` - Examples of Chainlit wrapper integration

### Advanced Patterns
- `memory_patterns.py` - Different approaches to implementing agent memory
- `tool_integration.py` - Examples of integrating external tools
- `conditional_routing.py` - Advanced routing patterns in LangGraph

### Real-world Use Cases
- `document_qa_bot/` - Complete example of a document Q&A system
- `data_processing_pipeline/` - Data processing agent implementation
- `research_assistant/` - Multi-tool research agent example

## Getting Started

Each example includes:
- Clear documentation explaining the use case
- Step-by-step implementation guide
- Configuration examples
- Testing instructions

## Running Examples

```bash
# Make sure you have the template installed
uv sync --all-extras

# Set up your environment
cp .env.template .env
# Edit .env with your API keys

# Run individual examples
python examples/basic_agent_usage.py

# Or start the Chainlit interface to test interactively
chainlit run src/chainlit_app/app.py -w
```

## Contributing Examples

We welcome contributions of new examples! Please follow these guidelines:

1. **Clear Documentation**: Include thorough comments and README files
2. **Self-contained**: Each example should be runnable on its own
3. **Best Practices**: Follow the established patterns from the template
4. **Testing**: Include instructions for testing the example

## Support

If you have questions about any examples or need help adapting them for your use case, please open an issue in the repository.
