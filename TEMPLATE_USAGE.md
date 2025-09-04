# Template Usage Guide

This guide explains how to use the LangGraph Agents Template repository to build your own AI agents.

## Overview

This repository provides 5 production-ready agent templates that demonstrate different LangGraph patterns. You can use these as starting points for your own agent development projects.

## Quick Start

### 1. Clone and Setup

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

### 2. Explore Available Templates

Start the Chainlit interface to explore the available agent templates:

```bash
chainlit run src/chainlit_app/app.py -w
```

This will open a web interface where you can:
- Test each agent template
- Understand their capabilities
- See how they work in practice

### 3. Choose Your Template

Based on your use case, choose the most appropriate template:

| Template | Use Case | Key Features |
|----------|----------|--------------|
| **React Agent** | Tool-calling, multi-step tasks | Dynamic tool selection, conversation memory |
| **Retrieval Agent** | Document Q&A, knowledge bases | RAG, vector search, source citation |
| **Memory Agent** | Long-term conversations | Persistent memory, fact extraction |
| **Data Enrichment** | Data processing pipelines | File processing, data transformation |
| **Simple Agent** | Custom development starting point | Clean, minimal template |

## Customizing a Template

### Step 1: Copy the Template

```bash
# Copy your chosen template
cp -r src/agents/general/react_agent src/agents/general/my_custom_agent
```

### Step 2: Update the Agent Structure

Each agent follows this structure:
```
my_custom_agent/
├── __init__.py              # Module initialization
├── graph.py                 # LangGraph definition
└── utils/
    ├── __init__.py
    ├── context.py           # Context management
    ├── nodes.py             # Node implementations  
    ├── state.py             # State schema
    ├── tools.py             # Agent tools
    └── prompts/             # Prompt templates
```

### Step 3: Customize the Core Components

#### 3.1 Update State Schema (`utils/state.py`)

Define your agent's state structure:

```python
from typing import TypedDict, List, Optional, Any
from langchain_core.messages import BaseMessage

class MyCustomAgentState(TypedDict):
    """State schema for my custom agent."""
    messages: List[BaseMessage]
    # Add your custom state fields
    custom_data: Optional[str]
    processing_status: str
```

#### 3.2 Modify Context (`utils/context.py`)

Update the context class for your agent:

```python
from typing import Optional
from dataclasses import dataclass

@dataclass  
class MyCustomAgentContext:
    """Context for my custom agent."""
    model_name: str = "gpt-4o-mini"
    temperature: float = 0.1
    # Add your custom context fields
    custom_parameter: str = "default_value"
```

#### 3.3 Implement Nodes (`utils/nodes.py`)

Create or modify the node functions:

```python
from .state import MyCustomAgentState
from .context import MyCustomAgentContext

async def my_custom_node(
    state: MyCustomAgentState,
    context: MyCustomAgentContext
) -> MyCustomAgentState:
    """Custom node implementation."""
    # Your custom logic here
    return state
```

#### 3.4 Update Tools (`utils/tools.py`)

Add or modify tools for your agent:

```python
from langchain_core.tools import tool

@tool
def my_custom_tool(query: str) -> str:
    """Custom tool for my agent."""
    # Your tool implementation
    return f"Processed: {query}"
```

#### 3.5 Customize Prompts (`utils/prompts/`)

Update the prompt templates in the `prompts/` directory:

- `system.txt` - System role and instructions
- `human.txt` - Human message template  
- `response_format.py` - Pydantic response schemas

### Step 4: Update the Graph Definition (`graph.py`)

Modify the LangGraph workflow:

```python
from langgraph import StateGraph
from .utils.state import MyCustomAgentState
from .utils.nodes import my_custom_node
from .utils.context import MyCustomAgentContext

# Create context
context = MyCustomAgentContext()

# Build the graph
builder = StateGraph(MyCustomAgentState)
builder.add_node("custom_node", lambda state: my_custom_node(state, context))
builder.set_entry_point("custom_node")
builder.set_finish_point("custom_node")

graph = builder.compile()
```

### Step 5: Register Your Agent

#### 5.1 Update `langgraph.json`

Add your agent to the configuration:

```json
{
  "dependencies": ["."],
  "graphs": {
    "my_custom_agent": "src.agents.general.my_custom_agent.graph:graph",
    "react_agent": "src.agents.general.react_agent.graph:graph",
    // ... other agents
  },
  "env": ".env",
  "image_distro": "wolfi"
}
```

#### 5.2 Create Chainlit Wrapper

Create a wrapper in `src/chainlit_app/agent_wrappers/`:

```python
# src/chainlit_app/agent_wrappers/my_custom_agent_wrapper.py
from .base import AgentWrapper
from typing import Dict, Any, AsyncIterator

class MyCustomAgentWrapper(AgentWrapper):
    """Chainlit wrapper for my custom agent."""
    
    def __init__(self, agent_name: str = "my_custom_agent"):
        super().__init__(agent_name)
    
    async def process_message(
        self, 
        message: str, 
        **kwargs
    ) -> AsyncIterator[str]:
        """Process message and stream response."""
        # Implementation here
        yield "Response from my custom agent"
```

#### 5.3 Update Agent Configuration

Add your agent to `src/chainlit_app/config/agents_config.yaml`:

```yaml
agents:
  my_custom_agent:
    display_name: "My Custom Agent"
    description: "Description of what my agent does"
    icon: "/public/icons/custom.png"
    category: "Custom"
    features:
      - "Custom feature 1"
      - "Custom feature 2"
    settings:
      custom_setting: "value"
```

## Testing Your Agent

### 1. Test with Chainlit

```bash
# Start the web interface
chainlit run src/chainlit_app/app.py -w
```

Select your agent from the sidebar and test its functionality.

### 2. Test with LangGraph CLI

```bash
# Test the agent directly
langgraph dev
```

This starts a local development server where you can test your agent.

### 3. Unit Testing

Create tests for your agent components:

```python
# tests/test_my_custom_agent.py
import pytest
from src.agents.general.my_custom_agent.utils.nodes import my_custom_node

async def test_my_custom_node():
    """Test custom node functionality."""
    # Test implementation
    pass
```

## Deployment

### 1. Local Deployment

```bash
# Install in production mode
uv pip install -e .

# Run Chainlit in production
chainlit run src/chainlit_app/app.py --host 0.0.0.0 --port 8000
```

### 2. Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY . .

RUN pip install uv
RUN uv sync --all-extras

EXPOSE 8000
CMD ["chainlit", "run", "src/chainlit_app/app.py", "--host", "0.0.0.0", "--port", "8000"]
```

### 3. Cloud Deployment

The agents can be deployed on various platforms:
- **Heroku**: Use the included `requirements.txt`
- **Railway**: Deploy directly from GitHub
- **AWS/GCP/Azure**: Use container deployment
- **Vercel**: For frontend-only deployments

## Best Practices

### 1. Development Workflow

1. **Start Small**: Begin with the Simple Agent template
2. **Incremental Changes**: Make small, testable changes
3. **Test Frequently**: Use the Chainlit interface for rapid testing
4. **Document Changes**: Update docstrings and comments
5. **Version Control**: Use Git branches for different features

### 2. Code Organization

- **Follow Patterns**: Use the established directory structure
- **Separate Concerns**: Keep nodes, tools, and prompts separate
- **Reuse Utilities**: Leverage shared utilities in `src/utils/`
- **Clear Naming**: Use descriptive names for nodes and functions

### 3. Performance

- **Async Operations**: Use async/await for I/O operations
- **Streaming**: Implement streaming for better user experience  
- **Caching**: Cache expensive operations when appropriate
- **Error Handling**: Implement robust error handling

### 4. Security

- **Environment Variables**: Never hardcode API keys
- **Input Validation**: Validate all user inputs
- **Rate Limiting**: Implement rate limiting for production
- **Logging**: Add appropriate logging for debugging

## Common Patterns

### 1. Adding Memory

```python
# In your state schema
class MyAgentState(TypedDict):
    messages: List[BaseMessage]
    memory: Dict[str, Any]

# In your nodes
def add_to_memory(state: MyAgentState, key: str, value: Any):
    if "memory" not in state:
        state["memory"] = {}
    state["memory"][key] = value
    return state
```

### 2. Tool Integration

```python
from langchain_core.tools import tool

@tool
def web_search(query: str) -> str:
    """Search the web for information."""
    # Implementation
    return results

# Add to your graph
builder.add_node("tool_node", create_tool_node([web_search]))
```

### 3. Conditional Routing

```python
def route_condition(state: MyAgentState) -> str:
    """Route based on state condition."""
    if state.get("needs_tools"):
        return "tool_node"
    return "final_node"

builder.add_conditional_edges(
    "decision_node",
    route_condition,
    {"tool_node": "tool_node", "final_node": "final_node"}
)
```

## Troubleshooting

### Common Issues

1. **Import Errors**: Check your Python path and module structure
2. **API Key Issues**: Verify your `.env` file configuration  
3. **Graph Compilation**: Ensure all nodes are properly connected
4. **Chainlit Integration**: Check wrapper implementation and configuration

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Performance Issues

- Profile your code with `cProfile`
- Use `langgraph` visualization tools
- Monitor API usage and costs

## Next Steps

1. **Explore Examples**: Check the `examples/` directory for more patterns
2. **Read Documentation**: Review `AGENT_DEVELOPMENT.md` for detailed guidelines
3. **Join Community**: Participate in GitHub Discussions
4. **Contribute**: Submit improvements back to the template

## Support

- **GitHub Issues**: Report bugs and request features
- **GitHub Discussions**: Ask questions and share ideas
- **Documentation**: Check the `docs/` directory for more guides

Happy agent building! 🚀
