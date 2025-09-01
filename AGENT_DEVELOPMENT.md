# Agent Development Guidelines

This document provides comprehensive guidelines for developing LangGraph-based agents within the Stromy framework. These guidelines ensure consistency, maintainability, and alignment with both LangGraph best practices and Stromy's architectural principles.

## Table of Contents

1. [Project Architecture Overview](#project-architecture-overview)
2. [Agent Structure Requirements](#agent-structure-requirements)
3. [LangGraph Best Practices](#langgraph-best-practices)
4. [Stromy Utils Integration](#stromy-utils-integration)
5. [Code Quality Standards](#code-quality-standards)
6. [Development Workflow](#development-workflow)
7. [Implementation Guide](#implementation-guide)
8. [Examples and Templates](#examples-and-templates)
9. [Common Patterns and Anti-patterns](#common-patterns-and-anti-patterns)

## Project Architecture Overview

### Agent Categorization

Agents are organized by category and functionality within `stromy/agents/`:

```
stromy/agents/
├── general/           # General-purpose agents
│   ├── react_agent/   # Conversational agent with tools
│   └── rag_agent/     # Retrieval-augmented generation
├── miner/            # Data extraction agents
│   ├── text_mining/  # Text analysis and extraction
│   └── image_mining/ # Image processing and analysis
└── [category]/       # Other domain-specific categories
    └── [agent_name]/ # Individual agent implementations
```

### Shared Components Philosophy

- **Reuse over Reinvention**: Leverage existing utilities from `stromy/utils/`
- **Consistency**: Follow established patterns across all agents
- **Modularity**: Build composable components that can be shared
- **Dynamic Prompts**: **NEVER hardcode prompts in code** - always use prompt files in `prompts/` subfolders

## Agent Structure Requirements

Every agent must follow this mandatory structure:

```
agent_name/
├── utils/
│   ├── __init__.py
│   ├── context.py     # Context configuration (required)
│   ├── state.py       # State management (required)
│   ├── nodes.py       # Node functions (required)
│   └── tools.py       # Tool definitions (required)
├── prompts/
│   └── main_prompt/   # Default prompt folder (required)
│       ├── system.txt # System message (required)
│       ├── human.txt  # Human message (optional)
│       └── response_format.py # Pydantic schemas (optional)
└── graph.py          # Graph definition (required)
```

### File Specifications

#### 1. `utils/context.py`

Defines agent configuration and context management:

```python
"""Context configuration for the [Agent Name]."""

from __future__ import annotations

import os
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Annotated, Dict

from stromy.utils.prompt_loader import load_all_prompts_from_subfolders, Prompt


@dataclass(kw_only=True)
class [AgentName]Context:
    """The context for the [Agent Name]."""

    prompt_folder_path: str = field(
        default="",
        metadata={
            "description": "Path to the folder containing prompt subfolders. "
            "If empty, uses the default prompts folder."
        },
    )

    prompts: Dict[str, Prompt] = field(
        default_factory=dict,
        metadata={"description": "All loaded prompts from subfolders."},
    )
    
    _prompts_loaded: bool = field(
        default=False,
        metadata={"description": "Flag to track if prompts have been loaded."},
    )

    model: Annotated[str, {"__template_metadata__": {"kind": "llm"}}] = field(
        default="openai/gpt-4",
        metadata={
            "description": "The language model to use. Format: provider/model-name."
        },
    )

    # Add agent-specific configuration fields here
    
    def __post_init__(self) -> None:
        """Initialize context with environment variables."""
        for f in fields(self):
            if not f.init:
                continue
            if getattr(self, f.name) == f.default:
                setattr(self, f.name, os.environ.get(f.name.upper(), f.default))
        
        # Set default prompt folder path
        if not self.prompt_folder_path:
            current_dir = Path(__file__).parent
            self.prompt_folder_path = str(current_dir / "prompts")

    async def ensure_prompts_loaded(self) -> None:
        """Ensure prompts are loaded asynchronously."""
        if self._prompts_loaded:
            return
            
        try:
            self.prompts = await load_all_prompts_from_subfolders(
                self.prompt_folder_path
            )
        except Exception as e:
            # Try fallback folder if primary fails
            fallback_path = str(Path(__file__).parent / "prompts")
            if self.prompt_folder_path != fallback_path:
                try:
                    self.prompts = await load_all_prompts_from_subfolders(fallback_path)
                except Exception as fallback_error:
                    raise RuntimeError(
                        f"Failed to load prompts from both '{self.prompt_folder_path}' "
                        f"and fallback '{fallback_path}': {e}, {fallback_error}"
                    )
            else:
                raise RuntimeError(f"Failed to load prompts: {e}")
        
        if "main_prompt" not in self.prompts:
            raise RuntimeError(
                f"No 'main_prompt' found in prompts folder '{self.prompt_folder_path}'"
            )
        self._prompts_loaded = True
```

#### 2. `utils/state.py`

Defines the agent's state schema:

```python
"""State definitions for the [Agent Name]."""

from __future__ import annotations
from typing_extensions import TypedDict, Annotated
from langgraph.graph import MessagesState, add_messages
from langgraph.managed import IsLastStep


class [AgentName]State(MessagesState):
    """Complete state for the [Agent Name]."""
    
    # Core LangGraph state
    is_last_step: IsLastStep
    
    # Add agent-specific state fields here
    # Example:
    # current_task: str
    # processing_status: str
    # extracted_data: list
```

#### 3. `utils/nodes.py`

Implements the graph node functions:

```python
"""Node functions for the [Agent Name]."""

import logging
from datetime import UTC, datetime
from typing import Dict, List, Literal, cast

from langchain_core.messages import AIMessage
from langgraph.prebuilt import ToolNode
from langgraph.runtime import Runtime

from .context import [AgentName]Context
from .state import [AgentName]State
from .tools import TOOLS
from .utils import load_chat_model

logger = logging.getLogger(__name__)


async def call_model(
    state: [AgentName]State, runtime: Runtime[[AgentName]Context]
) -> Dict[str, List[AIMessage]]:
    """Call the LLM powering the agent."""
    # Ensure prompts are loaded
    await runtime.context.ensure_prompts_loaded()
    
    # Initialize model with tools
    model = load_chat_model(runtime.context.model).bind_tools(TOOLS)

    # Prepare template variables
    template_vars = {
        "system_time": datetime.now(tz=UTC).isoformat(),
        # Add more template variables as needed
    }
    
    # Format messages using the main_prompt template
    prompt = runtime.context.prompts["main_prompt"]
    formatted_messages = prompt.prompt_template.format_messages(**template_vars)
    
    # Combine template and conversation messages
    all_messages = formatted_messages + state["messages"]
    
    logger.info(f"Processing with {len(formatted_messages)} template messages")

    # Get model response
    response = cast(AIMessage, await model.ainvoke(all_messages))

    # Handle last step with pending tool calls
    if state["is_last_step"] and response.tool_calls:
        return {
            "messages": [
                AIMessage(
                    id=response.id,
                    content="Sorry, I could not complete the task in the specified number of steps.",
                )
            ]
        }

    return {"messages": [response]}


def route_model_output(state: [AgentName]State) -> Literal["__end__", "tools"]:
    """Route based on model output."""
    last_message = state["messages"][-1]
    if not isinstance(last_message, AIMessage):
        raise ValueError(f"Expected AIMessage, got {type(last_message).__name__}")
    
    if not last_message.tool_calls:
        return "__end__"
    return "tools"


# Initialize tool node
tools_node = ToolNode(TOOLS)
```

#### 4. `utils/tools.py`

Defines available tools for the agent:

```python
"""Tools for the [Agent Name]."""

from typing import Any, Callable, List, Optional

# Import tool implementations or create custom ones
# Example:
# from langchain_tavily import TavilySearch
# from stromy.utils.database_operations import save_to_csv

# Define tool functions
async def example_tool(parameter: str) -> dict:
    """Example tool function."""
    # Implement tool logic here
    return {"result": f"Processed: {parameter}"}


# List all available tools
TOOLS: List[Callable[..., Any]] = [
    example_tool,
    # Add more tools here
]
```

#### 5. `utils/utils.py` (Optional)

Helper functions specific to the agent:

```python
"""Utility functions for the [Agent Name]."""

from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel


def load_chat_model(fully_specified_name: str) -> BaseChatModel:
    """Load a chat model from a fully specified name."""
    provider, model = fully_specified_name.split("/", maxsplit=1)
    return init_chat_model(model, model_provider=provider)


# Add agent-specific utility functions here
```

#### 6. `graph.py`

Main graph definition and compilation:

```python
"""
[Agent Name] - [Brief description]

This module defines a LangGraph StateGraph for [agent purpose].
"""

import logging
from langgraph.graph import StateGraph

from .utils.state import [AgentName]State
from .utils.context import [AgentName]Context
from .utils.nodes import call_model, route_model_output, tools_node

logger = logging.getLogger(__name__)

# Create the graph builder
builder = StateGraph([AgentName]State, context_schema=[AgentName]Context)

# Add nodes
builder.add_node(call_model)
builder.add_node("tools", tools_node)

# Define flow
builder.add_edge("__start__", "call_model")
builder.add_conditional_edges("call_model", route_model_output)
builder.add_edge("tools", "call_model")

# Compile the graph
graph = builder.compile(name="[Agent Name]")
```

## LangGraph Best Practices

### State Management

1. **Use TypedDict for State Schema**:
   ```python
   from typing_extensions import TypedDict
   
   class AgentState(TypedDict):
       messages: Annotated[list, add_messages]
       custom_field: str
   ```

2. **Leverage MessagesState Base Class**:
   - Inherit from `MessagesState` for conversation handling
   - Add custom fields as needed
   - Use `IsLastStep` for step management

3. **State Update Patterns**:
   ```python
   # Return dictionary with state updates
   return {"custom_field": "new_value", "messages": [response]}
   ```

### Node Function Design

1. **Async by Default**:
   ```python
   async def node_function(state: State, runtime: Runtime[Context]) -> dict:
       # Node implementation
       return state_updates
   ```

2. **Proper Error Handling**:
   ```python
   try:
       result = await some_operation()
   except Exception as e:
       logger.error(f"Operation failed: {e}")
       return {"error": str(e)}
   ```

3. **Runtime Context Access**:
   ```python
   # Access configuration
   model_name = runtime.context.model
   
   # Load prompts
   await runtime.context.ensure_prompts_loaded()
   prompt = runtime.context.prompts["main_prompt"]
   ```

### Graph Construction

1. **Clear Node Organization**:
   ```python
   builder = StateGraph(State, context_schema=Context)
   builder.add_node("primary_task", primary_node)
   builder.add_node("tools", tools_node)
   builder.add_node("validation", validation_node)
   ```

2. **Conditional Routing**:
   ```python
   def route_decision(state: State) -> Literal["next_step", "__end__"]:
       if condition_met(state):
           return "__end__"
       return "next_step"
   
   builder.add_conditional_edges("decision_node", route_decision)
   ```

3. **Tool Integration**:
   ```python
   from langgraph.prebuilt import ToolNode
   
   tools_node = ToolNode(TOOLS)
   model_with_tools = model.bind_tools(TOOLS)
   ```

## Stromy Utils Integration

### Prompt Loading

Always use `stromy.utils.prompt_loader` for dynamic prompt management:

```python
from stromy.utils.prompt_loader import load_all_prompts_from_subfolders, Prompt

# In context class
async def ensure_prompts_loaded(self) -> None:
    if not self._prompts_loaded:
        self.prompts = await load_all_prompts_from_subfolders(self.prompt_folder_path)
        self._prompts_loaded = True
```

### Database Operations

Use `stromy.utils.database_operations` for data persistence:

```python
from stromy.utils.database_operations import save_dataframe_to_csv, detect_list_columns

# Save extracted data
await save_dataframe_to_csv(df, output_path, detect_lists=True)
```

### Document Processing

Leverage document loading utilities:

```python
from stromy.utils.document_loading import load_multiple_documents

# Load documents for processing
documents = await load_multiple_documents(input_path, metadata_config)
```

### File Operations

Use standardized file operations:

```python
from stromy.utils.file_operations import list_files_by_extension, get_file_type

# Get files for processing
files = list_files_by_extension(directory, ['.pdf', '.docx'])
```

## Code Quality Standards

### Logging

Use consistent logging patterns:

```python
import logging

logger = logging.getLogger(__name__)

# In functions
logger.info(f"Processing {len(items)} items")
logger.warning(f"Unexpected condition: {condition}")
logger.error(f"Operation failed: {error}")
```

### Type Hints

Provide comprehensive type hints:

```python
from typing import Dict, List, Optional, Union, Any
from typing_extensions import TypedDict

async def process_data(
    input_data: List[Dict[str, Any]], 
    config: Optional[Dict[str, str]] = None
) -> Dict[str, Union[str, int]]:
    """Process input data with optional configuration."""
    pass
```

### Error Handling

Implement robust error handling:

```python
try:
    result = await risky_operation()
except SpecificError as e:
    logger.error(f"Specific error occurred: {e}")
    # Handle specific error
    return error_response
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    # Handle general error
    raise
```

### Documentation

Document all public functions and classes:

```python
async def complex_function(param1: str, param2: int) -> Dict[str, Any]:
    """
    Perform complex operation with given parameters.
    
    Args:
        param1: Description of first parameter
        param2: Description of second parameter
        
    Returns:
        Dictionary containing operation results
        
    Raises:
        ValueError: If parameters are invalid
    """
    pass
```

### Import Organization

Organize imports consistently:

```python
# Standard library
import logging
import os
from pathlib import Path
from typing import Dict, List

# Third-party
from langchain_core.messages import AIMessage
from langgraph.graph import StateGraph

# Stromy utilities
from stromy.utils.prompt_loader import load_all_prompts_from_subfolders

# Local imports
from .context import AgentContext
from .state import AgentState
```

## Development Workflow

### 1. Initial Setup

```bash
# Create agent directory structure
mkdir -p stromy/agents/[category]/[agent_name]/{utils,prompts/main_prompt}
cd stromy/agents/[category]/[agent_name]

# Create required files
touch utils/{__init__.py,context.py,state.py,nodes.py,tools.py}
touch prompts/main_prompt/system.txt
touch graph.py
```

### 2. Development Process

1. **Define Context**: Start with `utils/context.py`
2. **Design State**: Create `utils/state.py` 
3. **Implement Tools**: Build `utils/tools.py`
4. **Create Nodes**: Develop `utils/nodes.py`
5. **Build Graph**: Assemble `graph.py`
6. **Create Prompts**: Design prompt templates
7. **Test Integration**: Verify with LangGraph

### 3. Testing

Use LangGraph development tools:

```bash
# Start development server
langgraph up

# Test agent in isolation
langgraph test

# Build for deployment
langgraph build
```

### 4. Registration

Add to `langgraph.json`:

```json
{
  "graphs": {
    "agent_name": "stromy.agents.[category].[agent_name].graph:graph"
  }
}
```

## Implementation Guide

### Step-by-Step Agent Creation

#### Step 1: Plan Your Agent

1. **Define Purpose**: What will the agent accomplish?
2. **Identify Tools**: What tools does it need?
3. **Design State**: What information must be tracked?
4. **Plan Flow**: How will the agent process requests?

#### Step 2: Create Basic Structure

```bash
# Create directory
mkdir -p stromy/agents/[category]/[agent_name]

# Copy from react_agent template
cp -r stromy/agents/general/react_agent/* stromy/agents/[category]/[agent_name]/

# Customize for your agent
```

#### Step 3: Customize Context

Update `utils/context.py`:

1. Rename class to `[AgentName]Context`
2. Add agent-specific configuration fields
3. Update model defaults if needed
4. Ensure prompt loading works correctly

#### Step 4: Design State Schema

Update `utils/state.py`:

1. Rename class to `[AgentName]State`
2. Add required state fields for your use case
3. Use appropriate types and annotations

#### Step 5: Implement Tools

Update `utils/tools.py`:

1. Import or create required tools
2. Implement custom tool functions
3. Test tool functionality independently

#### Step 6: Build Nodes

Update `utils/nodes.py`:

1. Customize `call_model` for your agent's needs
2. Implement custom routing logic if needed
3. Add specialized processing nodes

#### Step 7: Assemble Graph

Update `graph.py`:

1. Import your custom components
2. Define the graph flow
3. Add conditional routing as needed

#### Step 8: Create Prompts

In `prompts/main_prompt/`:

1. Write `system.txt` with clear instructions
2. Add `human.txt` if needed  
3. Create `response_format.py` for structured output

**⚠️ CRITICAL: Never hardcode prompts in your code. Always use the prompts subfolder and `stromy.utils.prompt_loader`**

## Examples and Templates

### React Agent Pattern

The React Agent provides an excellent template for conversational agents with tool capabilities:

```python
# Key characteristics:
# - MessagesState for conversation tracking
# - Tool binding and execution
# - Conditional routing based on tool calls
# - Dynamic prompt loading
# - Runtime context management
```

### Custom Tool Example

```python
async def data_extraction_tool(text: str, schema: str) -> dict:
    """Extract structured data from text using specified schema."""
    runtime = get_runtime(AgentContext)
    
    # Use configured model
    model = load_chat_model(runtime.context.model)
    
    # Process extraction
    result = await model.ainvoke([
        ("system", f"Extract data matching this schema: {schema}"),
        ("human", text)
    ])
    
    return {"extracted_data": result.content}
```

### Multi-Step Processing Node

```python
async def multi_step_processor(
    state: AgentState, runtime: Runtime[AgentContext]
) -> dict:
    """Process data through multiple steps."""
    
    # Step 1: Validate input
    if not state.get("input_data"):
        return {"error": "No input data provided"}
    
    # Step 2: Process data
    processed = await process_step(state["input_data"])
    
    # Step 3: Validate output
    if not validate_output(processed):
        return {"error": "Processing validation failed"}
    
    # Step 4: Save results
    await save_results(processed, runtime.context.output_path)
    
    return {
        "processed_data": processed,
        "status": "completed",
        "messages": [AIMessage(content="Processing completed successfully")]
    }
```

## Common Patterns and Anti-patterns

### ✅ Best Practices

1. **Always Use Async/Await**:
   ```python
   async def node_function(state, runtime):
       result = await async_operation()
       return {"field": result}
   ```

2. **Proper Error Boundaries**:
   ```python
   try:
       result = await risky_operation()
   except SpecificError:
       # Handle gracefully
       return {"error": "Known issue occurred"}
   ```

3. **Context-Aware Tool Design**:
   ```python
   async def context_aware_tool(param: str) -> dict:
       runtime = get_runtime(AgentContext)
       # Use runtime.context for configuration
   ```

4. **Structured State Updates**:
   ```python
   return {
       "field1": new_value,
       "messages": [new_message],
       "status": "updated"
   }
   ```

### ❌ Anti-patterns

1. **Blocking Operations**:
   ```python
   # DON'T: Use synchronous operations
   def bad_node(state, runtime):
       result = blocking_operation()  # Blocks event loop
   ```

2. **Direct State Mutation**:
   ```python
   # DON'T: Mutate state directly
   def bad_node(state, runtime):
       state["field"] = "new_value"  # Direct mutation
       return state
   ```

3. **Hardcoded Configuration**:
   ```python
   # DON'T: Hardcode values
   model = "gpt-4"  # Should use runtime.context.model
   ```

4. **Missing Error Handling**:
   ```python
   # DON'T: Ignore potential errors
   async def bad_node(state, runtime):
       result = await might_fail()  # No error handling
       return {"result": result}
   ```

5. **Ignoring Prompt Loading**:
   ```python
   # DON'T: Assume prompts are loaded
   prompt = runtime.context.prompts["main_prompt"]  # Might not exist
   
   # DO: Ensure prompts are loaded
   await runtime.context.ensure_prompts_loaded()
   prompt = runtime.context.prompts["main_prompt"]
   ```

6. **Hardcoded Prompts**:
   ```python
   # DON'T: Hardcode prompts in your code
   system_message = "You are a helpful assistant..."  # Hardcoded
   
   # DO: Use prompt files and dynamic loading
   await runtime.context.ensure_prompts_loaded()
   prompt = runtime.context.prompts["main_prompt"]
   messages = prompt.prompt_template.format_messages(**template_vars)
   ```

## Conclusion

These guidelines provide a comprehensive framework for developing high-quality LangGraph agents within the Stromy ecosystem. By following these patterns and practices, you'll create maintainable, efficient, and consistent agents that integrate seamlessly with the broader Stromy framework.

Remember to:
- Always test your agents thoroughly
- Follow the established patterns
- Leverage existing utilities
- Document your implementations
- Consider error cases and edge conditions

For questions or clarifications, refer to the existing React Agent implementation as a reference example.