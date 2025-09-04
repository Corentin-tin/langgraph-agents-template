# LangGraph Agents Template - Development Guide

## Project Overview

This repository provides a comprehensive template for developing LangGraph-based AI agents with Chainlit web interface integration. It includes 5 working agent templates that demonstrate different patterns and capabilities.

## Key Components

**Core Architecture:**
- `src/agents/` - Agent template implementations with consistent structure
- `src/chainlit_app/` - Complete Chainlit web interface for testing and interaction
- `src/utils/` - Shared utilities for document processing, data operations, and prompt management
- `langgraph.json` - Agent configuration and registration
- Agent wrappers for seamless Chainlit integration

**Available Templates:**
- **React Agent** - Tool-calling conversational agent
- **Retrieval Agent** - RAG-based document Q&A
- **Memory Agent** - Persistent conversation memory
- **Data Enrichment Agent** - Structured data processing
- **Simple Agent** - Basic template for custom development

## Development Workflow

### Quick Start
```bash
# Clone and setup
git clone https://github.com/your-org/langgraph-agents-template.git
cd langgraph-agents-template
uv sync --all-extras

# Configure environment
cp .env.template .env
# Edit .env with your API keys

# Start web interface
chainlit run src/chainlit_app/app.py -w
```

### Template Customization
1. **Choose Template**: Select the agent that best matches your use case
2. **Copy Structure**: Create a new agent directory following the established pattern
3. **Customize Components**: Modify state, nodes, tools, and prompts
4. **Register Agent**: Add to `langgraph.json` and create Chainlit wrapper
5. **Test & Iterate**: Use the web interface for rapid development

### Agent Structure
Each agent follows this consistent pattern:
```
agent_name/
├── __init__.py              # Module initialization
├── graph.py                 # LangGraph workflow definition
└── utils/
    ├── context.py           # Agent context and configuration
    ├── nodes.py             # Node implementations
    ├── state.py             # State schema definitions
    ├── tools.py             # Agent-specific tools
    └── prompts/             # Dynamic prompt templates
        └── [prompt_name]/
            ├── system.txt   # System instructions
            ├── human.txt    # Human message template
            └── response_format.py  # Pydantic schemas
```

## Key Features

### LangGraph Integration
- **StateGraph Architecture**: Each agent implements a clear state management pattern
- **Node-based Processing**: Modular node functions for different processing steps
- **Conditional Routing**: Smart routing between nodes based on state
- **Tool Integration**: Seamless tool calling and execution

### Chainlit Web Interface
- **Agent Selection**: Easy switching between different agent templates
- **Real-time Testing**: Interactive testing of agent capabilities
- **File Upload**: Support for document processing agents
- **Streaming Responses**: Real-time response streaming for better UX

### Shared Utilities
- **Document Loading**: Advanced document processing with metadata support
- **Database Operations**: Data persistence and CSV operations
- **Prompt Management**: Dynamic prompt loading and template processing
- **Template Processing**: Variable substitution and template management

## Best Practices

### Agent Development
- **Follow Patterns**: Use the established directory structure and naming conventions
- **Modular Design**: Keep nodes, tools, and prompts separate and focused
- **Error Handling**: Implement robust error handling in all components
- **Documentation**: Maintain clear docstrings and comments

### Code Organization
- **State Management**: Define clear state schemas with TypedDict
- **Context Pattern**: Use context classes for agent configuration
- **Tool Integration**: Implement tools as separate, testable functions
- **Prompt Management**: Store prompts in separate files, never hardcode

### Testing and Deployment
- **Web Interface Testing**: Use Chainlit for rapid development and testing
- **Unit Testing**: Test individual components in isolation
- **Integration Testing**: Test complete agent workflows
- **Environment Management**: Use environment variables for all configuration

## Common Patterns

### Adding Memory
```python
# State schema with memory
class MyAgentState(TypedDict):
    messages: List[BaseMessage]
    memory: Dict[str, Any]

# Memory management in nodes
def update_memory(state: MyAgentState, key: str, value: Any) -> MyAgentState:
    if "memory" not in state:
        state["memory"] = {}
    state["memory"][key] = value
    return state
```

### Tool Integration
```python
from langchain_core.tools import tool

@tool
def custom_tool(input_data: str) -> str:
    """Custom tool for specific functionality."""
    # Tool implementation
    return processed_result

# Add to agent graph
from langgraph.prebuilt import create_tool_node
tool_node = create_tool_node([custom_tool])
```

### Conditional Routing
```python
def route_condition(state: MyAgentState) -> str:
    """Route based on state conditions."""
    if state.get("needs_tools"):
        return "tool_node"
    elif state.get("needs_memory"):
        return "memory_node"
    return "final_node"

# Add conditional edges
builder.add_conditional_edges(
    "decision_node",
    route_condition,
    {
        "tool_node": "tool_node",
        "memory_node": "memory_node", 
        "final_node": "final_node"
    }
)
```

## Configuration Management

### Environment Variables
```bash
# Required for most agents
OPENAI_API_KEY=your_key
ANTHROPIC_API_KEY=your_key

# For retrieval capabilities
TAVILY_API_KEY=your_key

# Optional: LangSmith tracing
LANGCHAIN_API_KEY=your_key
LANGCHAIN_TRACING_V2=true
```

### Agent Configuration
Each agent can be configured via the `agents_config.yaml`:
- Display settings for Chainlit interface
- Feature flags and capabilities
- UI component configuration
- File type support

## Advanced Features

### Streaming Responses
All agents support streaming responses through the Chainlit interface, providing real-time feedback during processing.

### File Processing
Document processing agents support various file types:
- PDF documents
- Text files
- Markdown files
- CSV data files
- Excel spreadsheets

### Memory Persistence
Memory-enabled agents can maintain context across sessions and store important information for personalized interactions.

## Troubleshooting

### Common Issues
1. **Import Errors**: Ensure all dependencies are installed via `uv sync --all-extras`
2. **API Key Issues**: Verify environment variables in `.env` file
3. **Graph Compilation**: Check that all nodes are properly connected
4. **Chainlit Integration**: Verify wrapper implementation and configuration

### Development Tips
- Use the Chainlit interface for rapid testing and debugging
- Enable LangSmith tracing for detailed execution monitoring
- Implement comprehensive logging for production debugging
- Follow the established patterns for consistency

## Next Steps

1. **Explore Templates**: Try each agent template to understand their capabilities
2. **Read Documentation**: Review `TEMPLATE_USAGE.md` for detailed customization guide
3. **Build Your Agent**: Choose a template and start customizing for your use case
4. **Contribute**: Share improvements back to the template repository

This template repository provides everything you need to build production-ready LangGraph agents with professional web interfaces. Happy building! 🚀
