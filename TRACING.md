# LangGraph Agent Tracing Guide

This guide explains how to enable tracing and observability for your LangGraph agents using **Arize AX**. Tracing helps you debug, monitor, and optimize your agents by providing detailed execution logs and performance metrics.

## Quick Start with Arize AX

### 1. Install Dependencies

```bash
uv add openinference-instrumentation-langchain arize-otel
```

### 2. Configure Environment Variables

Add to your `.env` file:

```bash
# Arize AX Configuration
ARIZE_SPACE_ID=your_space_id
ARIZE_API_KEY=your_arize_api_key
```

You can find these values in your [Arize AX dashboard](https://app.arize.com):
- **Space ID**: Found in your space URL or settings
- **API Key**: Generate from Settings → API Keys

### 3. Enable Tracing

```python
from src.utils.tracing import setup_tracing

# Call once at application startup
setup_tracing()
```

That's it! All LangGraph agent executions will now be traced to Arize AX.

---

## Detailed Setup

### The Tracing Utility

The `src/utils/tracing.py` module provides a simple interface for enabling Arize AX tracing:

```python
from src.utils.tracing import setup_tracing

# Basic usage (uses environment variables)
setup_tracing()

# With custom project name
setup_tracing(project_name="my-langgraph-agents")

# With explicit credentials
setup_tracing(
    space_id="your_space_id",
    api_key="your_api_key",
    project_name="my-project"
)
```

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ARIZE_SPACE_ID` | Yes | Your Arize space identifier |
| `ARIZE_API_KEY` | Yes | API key for authentication |
| `ARIZE_PROJECT_NAME` | No | Project name (default: "langgraph-agents") |

### Using with the React Agent

The react agent is pre-configured to support tracing. To enable:

```python
from src.utils.tracing import setup_tracing
from src.agents.general.react_agent import graph

# Enable tracing before running the agent
setup_tracing()

# Run your agent - traces are automatically captured
result = graph.invoke({
    "messages": [("user", "What's the weather in Paris?")]
})
```

### Using with Chainlit

Tracing is automatically initialized in the Chainlit app when `ARIZE_API_KEY` is set:

```bash
# Start Chainlit with tracing enabled
chainlit run src/chainlit_app/app.py -w
```

---

## What Gets Traced

Arize AX captures detailed traces including:

- **LLM Calls**: Model, prompts, completions, tokens, latency
- **Tool Executions**: Tool name, inputs, outputs, duration
- **Graph Transitions**: Node-to-node flow, routing decisions
- **Embeddings**: Vector representations (if used)
- **Errors**: Exceptions, retries, failures

### Example Trace View

```
📊 React Agent Run
├── 🤖 call_model (2.3s)
│   ├── LLM: gpt-4o-mini
│   ├── Tokens: 150 in / 45 out
│   └── Tool calls: [get_weather]
├── 🔧 tools (1.1s)
│   └── get_weather("Paris") → "Sunny, 22°C"
└── 🤖 call_model (1.8s)
    ├── LLM: gpt-4o-mini
    └── Response: "The weather in Paris is sunny..."
```

---

## Best Practices

### 1. Use Project Names for Organization

```python
# Separate projects for different environments
setup_tracing(project_name="langgraph-dev")      # Development
setup_tracing(project_name="langgraph-staging")  # Staging
setup_tracing(project_name="langgraph-prod")     # Production
```

### 2. Add Custom Metadata

Enhance traces with custom metadata for better filtering:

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

### 3. Use Tags for Filtering

```python
config = RunnableConfig(
    tags=["production", "react-agent", "customer-support"]
)
```

### 4. Disable Tracing in Tests

```python
import os
os.environ["ARIZE_API_KEY"] = ""  # Disables tracing
```

Or simply don't call `setup_tracing()` in test environments.

---

## Viewing Traces in Arize AX

1. Go to [app.arize.com](https://app.arize.com) (or your regional endpoint)
2. Navigate to your space
3. Select your project (e.g., "langgraph-agents")
4. View traces, filter by metadata, and analyze performance

### Key Features in Arize AX

- **Trace Timeline**: Visual representation of agent execution flow
- **LLM Analytics**: Token usage, latency distribution, cost tracking
- **Error Analysis**: Failed runs, exception details, retry patterns
- **Comparison**: Compare different agent versions or configurations
- **Alerts**: Set up alerts for anomalies or errors

---

## Alternative: LangSmith Tracing

If you prefer LangSmith (LangChain's native platform), you can use it instead:

```bash
# .env configuration for LangSmith
LANGCHAIN_API_KEY=your_langchain_api_key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=langgraph-agents-template
```

LangSmith tracing is automatically enabled when these environment variables are set - no code changes required.

### Comparison: Arize AX vs LangSmith

| Feature | Arize AX | LangSmith |
|---------|----------|-----------|
| Setup | Requires setup_tracing() | Auto (env vars only) |
| LangGraph integration | Via OpenInference | Native |
| ML observability | Comprehensive | LLM-focused |
| Custom dashboards | Yes | Limited |
| Embeddings analysis | Yes | Limited |
| Pricing | Free tier available | Free tier available |

---

## Troubleshooting

### Traces Not Appearing

1. **Check credentials**: Verify `ARIZE_SPACE_ID` and `ARIZE_API_KEY` are correct
2. **Verify setup_tracing() was called**: Must be called before any agent runs
3. **Check network**: Ensure connectivity to Arize endpoints
4. **Wait**: Traces may take 30-60 seconds to appear in the dashboard

### Import Errors

If you see `ModuleNotFoundError`:
```bash
uv add openinference-instrumentation-langchain arize-otel
```

### Regional Endpoints

For EU data residency, use the EU endpoint:
```python
setup_tracing(endpoint="https://otlp.eu-west-1a.arize.com/v1")
```

---

## Additional Resources

- [Arize AX Documentation](https://docs.arize.com/)
- [OpenInference Instrumentation](https://github.com/Arize-ai/openinference)
- [LangGraph Observability Guide](https://langchain-ai.github.io/langgraph/how-tos/observability/)
- [Arize Phoenix (Open Source)](https://docs.arize.com/phoenix) - Self-hosted alternative
