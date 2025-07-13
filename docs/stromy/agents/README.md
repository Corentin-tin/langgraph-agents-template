# Stromy Agents

Stromy includes LangGraph-based agents for document processing and analysis. These agents are designed to work with the project structures created by Stromy CLI.

## Available Agents

### Context-Free Miner (`cf_miner`)

The Context-Free Miner is a document processing agent that extracts structured information from documents following predefined specifications. Supports both sequential and parallel processing.

**Features:**
- Document processing with configurable prompts
- Recursive folder processing
- File extension filtering  
- Configurable model selection and temperature
- Parallel processing with configurable worker count
- Built with LangGraph for workflow orchestration

**[📖 Full CF Miner Documentation](text_miner/cf_miner.md)**

**Agent Structure:**
```
stromy/agents/text_miner/cf_miner/
├── cf_miner.py          # Main agent with parallel capabilities
├── utils/               # Agent utilities
│   ├── nodes.py         # LangGraph nodes with parallel processing
│   ├── state.py         # State management
│   └── tools.py         # Agent tools
```

## Usage

### Python API

```python
from stromy.agents.text_miner.cf_miner.cf_miner import invoke_graph

# Sequential processing (default)
results = invoke_graph(
    folder_path="project/input_loaded",
    prompt_folder="project/prompts/a_prompt",
    recursive=True,
    file_extensions=["txt", "md", "json"],
    model="gpt-4o-mini",
    model_temperature=0
    # max_workers=1 is the default, no need to specify
)

# Parallel processing
results = invoke_graph(
    folder_path="project/input_loaded",
    prompt_folder="project/prompts/a_prompt",
    recursive=True,
    file_extensions=["txt", "md", "json"],
    model="gpt-4o-mini",
    model_temperature=0,
    max_workers=4  # Parallel processing with 4 workers
)
```

### LangGraph CLI

```bash
# Start LangGraph development server
langgraph dev
```

### Configuration

The agent is configured in `langgraph.json`:

```json
{
  "dependencies": ["."],
  "graphs": {
    "cf_miner": "stromy.agents.text_miner.cf_miner.cf_miner:cf_miner"
  },
  "env": ".env",
  "image_distro": "wolfi"
}
```

## Creating Custom Agents

1. **Create agent directory** in `stromy/agents/`
2. **Define LangGraph workflow** with nodes and edges
3. **Implement state management** using TypedDict schemas
4. **Add agent tools** and utility functions
5. **Configure in `langgraph.json`**
6. **Export graph variable** for LangGraph discovery

### Example Agent Structure

```python
from langgraph.graph import StateGraph, END
from .utils.state import CustomState, CustomConfiguration
from .utils.nodes import process_node, analyze_node

custom_agent = (
    StateGraph(CustomState, config_schema=CustomConfiguration)
    .add_node("process", process_node)
    .add_node("analyze", analyze_node)
    .add_edge("__start__", "process")
    .add_edge("process", "analyze")
    .add_edge("analyze", END)
    .compile(name="Custom Agent")
)
```

## Integration with Stromy Projects

Agents work seamlessly with Stromy project structures:

1. **Create project** with `stromy init`
2. **Process documents** with `stromy process-docs`
3. **Run agents** on processed documents using prompt templates
4. **Output results** to project output directory

The agents use the standard prompt structure created by Stromy:
- `system.txt` - System role definition
- `human.txt` - Human interaction prompt  
- `response_format.py` - Pydantic response schemas