# LangGraph Agent Tracing Guide

This guide explains how to enable tracing and observability for your LangGraph agents. Tracing helps you debug, monitor, and optimize your agents by providing detailed execution logs and performance metrics.

## Overview

There are two main approaches for tracing LangGraph agents:

| Platform | Best For | Setup Complexity |
|----------|----------|------------------|
| **LangSmith** | LangChain/LangGraph native integration | Very Easy |
| **Arize Phoenix** | Advanced ML observability, custom dashboards | Moderate |

---

## Option 1: LangSmith Tracing (Recommended)

LangSmith is LangChain's native observability platform. It's the easiest to set up since it's built directly into LangGraph.

### Setup

1. **Get your API key** from [smith.langchain.com](https://smith.langchain.com)

2. **Add environment variables** to your `.env` file:

```bash
# LangSmith Tracing Configuration
LANGCHAIN_API_KEY=your_langchain_api_key_here
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=langgraph-agents-template
```

3. **Run your agent** - tracing is automatically enabled:

```bash
# Via Chainlit
chainlit run src/chainlit_app/app.py -w

# Via LangGraph CLI
langgraph dev
```

### Features

- ✅ **Zero-code integration** - Just set environment variables
- ✅ **Full trace visualization** - See every node, tool call, and LLM interaction
- ✅ **Automatic cost tracking** - Monitor token usage and costs
- ✅ **Debugging tools** - Replay traces, compare runs
- ✅ **Feedback collection** - Rate outputs directly in the UI

### Viewing Traces

1. Go to [smith.langchain.com](https://smith.langchain.com)
2. Select your project (e.g., `langgraph-agents-template`)
3. View detailed traces for each agent run

---

## Option 2: Arize Phoenix / OpenInference

Arize Phoenix provides advanced ML observability with OpenTelemetry-based instrumentation. This is useful if you prefer Arize's platform or need custom dashboards.

### Installation

```bash
# Install required dependencies
uv add openinference-instrumentation-langchain arize-otel
```

### Setup

1. **Create a tracing utility** at `src/utils/tracing.py`:

```python
"""
Arize Phoenix tracing setup for LangGraph agents.

This module provides OpenTelemetry-based tracing using Arize Phoenix
for observability and debugging of LangGraph agent executions.
"""

import os
from typing import Optional


def setup_tracing(
    space_id: Optional[str] = None,
    api_key: Optional[str] = None,
    project_name: str = "langgraph-agents"
) -> None:
    """
    Initialize Arize Phoenix tracing for LangGraph agents.

    This function sets up OpenTelemetry instrumentation to capture
    all LangChain/LangGraph operations and send them to Arize Phoenix.

    Args:
        space_id: Arize space ID (or set ARIZE_SPACE_ID env var)
        api_key: Arize API key (or set ARIZE_API_KEY env var)
        project_name: Project name for organizing traces

    Example:
        >>> from src.utils.tracing import setup_tracing
        >>> setup_tracing()  # Uses environment variables
        >>> # Now run your agents - traces will be sent to Arize
    """
    from openinference.instrumentation.langchain import LangChainInstrumentor
    from arize.otel import register

    # Get credentials from environment if not provided
    space_id = space_id or os.getenv("ARIZE_SPACE_ID")
    api_key = api_key or os.getenv("ARIZE_API_KEY")

    if not space_id or not api_key:
        raise ValueError(
            "Arize credentials required. Set ARIZE_SPACE_ID and ARIZE_API_KEY "
            "environment variables or pass them as arguments."
        )

    # Register with Arize and get tracer provider
    tracer_provider = register(
        space_id=space_id,
        api_key=api_key,
        project_name=project_name
    )

    # Instrument LangChain (this also covers LangGraph)
    LangChainInstrumentor().instrument(tracer_provider=tracer_provider)

    print(f"✓ Arize Phoenix tracing enabled for project: {project_name}")
```

2. **Add environment variables** to your `.env` file:

```bash
# Arize Phoenix Configuration
ARIZE_SPACE_ID=your_space_id
ARIZE_API_KEY=your_arize_api_key
```

3. **Initialize tracing** before running your agents:

```python
from src.utils.tracing import setup_tracing

# Call once at application startup
setup_tracing()

# Now run your agents - all traces are captured
from src.agents.general.react_agent import graph
result = graph.invoke({"messages": [("user", "Hello!")]})
```

### Integration with Chainlit

To enable Arize tracing in the Chainlit app, add this to `src/chainlit_app/app.py`:

```python
# At the top of app.py, before other imports
import os
if os.getenv("ARIZE_API_KEY"):
    from src.utils.tracing import setup_tracing
    setup_tracing()
```

### Features

- ✅ **OpenTelemetry-based** - Industry standard instrumentation
- ✅ **Custom dashboards** - Build your own observability views
- ✅ **ML-specific metrics** - Embeddings, model performance, drift detection
- ✅ **Multi-framework support** - Works with any OpenInference-instrumented library

---

## Comparison: LangSmith vs Arize Phoenix

| Feature | LangSmith | Arize Phoenix |
|---------|-----------|---------------|
| Setup complexity | Very Easy | Moderate |
| LangGraph integration | Native | Via OpenInference |
| Trace visualization | Excellent | Good |
| Custom dashboards | Limited | Extensive |
| Self-hosted option | No | Yes (Phoenix) |
| Pricing | Free tier available | Free tier available |
| Best for | LangChain ecosystem | Custom ML pipelines |

---

## Best Practices

### 1. Use Project Names for Organization

```bash
# Separate projects for different environments
LANGCHAIN_PROJECT=langgraph-agents-dev      # Development
LANGCHAIN_PROJECT=langgraph-agents-staging  # Staging
LANGCHAIN_PROJECT=langgraph-agents-prod     # Production
```

### 2. Add Custom Metadata

You can add custom metadata to your traces for better filtering:

```python
from langchain_core.runnables import RunnableConfig

config = RunnableConfig(
    metadata={
        "user_id": "user_123",
        "session_id": "session_abc",
        "agent_type": "react_agent"
    }
)

result = graph.invoke({"messages": messages}, config=config)
```

### 3. Disable Tracing in Tests

```bash
# In your test environment
LANGCHAIN_TRACING_V2=false
```

### 4. Use Tags for Filtering

```python
config = RunnableConfig(
    tags=["production", "react-agent", "customer-support"]
)
```

---

## Troubleshooting

### Traces Not Appearing

1. **Check API key**: Ensure `LANGCHAIN_API_KEY` is set correctly
2. **Verify tracing is enabled**: `LANGCHAIN_TRACING_V2=true`
3. **Check network**: Ensure your environment can reach the tracing endpoint
4. **Wait a moment**: Traces may take a few seconds to appear

### High Latency

If tracing adds noticeable latency:
- Tracing is async by default, but network issues can cause delays
- Consider using a local Phoenix instance for development
- Check your network connection to the tracing service

### Missing Tool Calls

Ensure you're using LangChain tools properly:
```python
from langchain_core.tools import tool

@tool
def my_tool(input: str) -> str:
    """Tool description."""
    return result
```

---

## Additional Resources

- [LangSmith Documentation](https://docs.smith.langchain.com/)
- [Arize Phoenix Documentation](https://docs.arize.com/phoenix)
- [OpenInference Instrumentation](https://github.com/Arize-ai/openinference)
- [LangGraph Observability Guide](https://langchain-ai.github.io/langgraph/how-tos/observability/)
