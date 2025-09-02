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
│   ├── retrieval_agent/    # RAG-based retrieval agent
│   ├── memory_agent/       # Agent with memory capabilities
│   ├── new_simple_agent/   # Simple agent template
│   └── data_enrichment_agent/ # Data enrichment processing
├── text_miner/        # Text mining and extraction agents
│   └── cf_miner/      # Context-free document miner
└── [category]/       # Other domain-specific categories
    └── [agent_name]/ # Individual agent implementations
```

### Shared Components Philosophy

- **Reuse over Reinvention**: Leverage existing utilities from `stromy/utils/`
- **Consistency**: Follow established patterns across all agents  
- **Modularity**: Build composable components that can be shared
- **Dynamic Prompts**: **NEVER hardcode prompts in code** - always use prompt files in `prompts/` subfolders
- **Simplicity First**: Use direct library functions instead of creating custom wrappers
- **Standard Formats**: Follow LangGraph conventions (e.g., `provider:model` format)

## Agent Structure Requirements

Every agent must follow this mandatory structure:

```
agent_name/
├── utils/
│   ├── __init__.py
│   ├── context.py     # Context configuration (required)
│   ├── state.py       # State management (required)
│   ├── nodes.py       # Node functions (required)
│   ├── tools.py       # Tool definitions (required)
│   └── prompts/       # Prompt subfolders (required)
│       ├── call_model/      # Primary node prompt folder (required) - matches primary processing node
│       │   ├── system.txt # System message (required)
│       │   ├── human.txt  # Human message (optional)
│       │   └── response_format.py # Pydantic schemas (required for structured output)
│       ├── node_name/ # Named after the node function that uses it
│       └── node_name_specific/ # For multiple prompts in same node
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
        default="openai:gpt-4.1",
        metadata={
            "description": "The language model to use. Format: provider:model-name."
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
            raise RuntimeError(
                f"Failed to load prompts from '{self.prompt_folder_path}': {e}. "
                f"Ensure the prompts folder exists and contains required prompt files."
            )
        
        # Strict requirement - no fallbacks  
        if "call_model" not in self.prompts:
            raise RuntimeError(
                f"Required prompt 'call_model' not found in '{self.prompt_folder_path}'. "
                f"Create prompts/call_model/ with system.txt and other required files."
            )
        self._prompts_loaded = True
```

#### 2. `utils/state.py`

Defines the agent's state schema. **Choose the appropriate pattern based on your agent type:**

**For Conversational Agents** (chat-based, tool-calling agents):
```python
"""State definitions for the [Agent Name]."""

from __future__ import annotations
from typing_extensions import TypedDict, Annotated
from langgraph.graph import MessagesState, add_messages
from langgraph.managed import IsLastStep


class [AgentName]State(MessagesState):
    """Complete state for conversational [Agent Name]."""
    
    # Use IsLastStep only if you need step management/limits
    is_last_step: IsLastStep
    
    # Add agent-specific state fields here
    # current_task: str
    # processing_status: str
```

**For Data Processing/Extraction Agents** (non-conversational, batch processing):
```python
"""State definitions for the [Agent Name]."""

from __future__ import annotations
from typing_extensions import TypedDict, Annotated, List, Dict, Any


class [AgentName]State(TypedDict):
    """Complete state for data processing [Agent Name]."""
    
    # Core processing state
    filenames: List[str]
    prompts: Dict[str, Any] 
    extracts: Dict[str, Any]
    errors: List[tuple]  # (error_type, error_message)
    
    # Add agent-specific state fields here
    # processing_status: str
    # current_batch: int
```

#### 3. `utils/nodes.py`

Implements the graph node functions. **Choose patterns based on your agent type:**

**For Conversational Agents:**
```python
"""Node functions for the [Agent Name]."""

import logging
from datetime import UTC, datetime
from typing import Dict, List, Literal, cast

from langchain_core.messages import AIMessage
from langgraph.prebuilt import ToolNode
from langgraph.runtime import Runtime
from langchain.chat_models import init_chat_model

from .context import [AgentName]Context
from .state import [AgentName]State
from .tools import TOOLS

logger = logging.getLogger(__name__)


async def call_model(
    state: [AgentName]State, runtime: Runtime[[AgentName]Context]
) -> Dict[str, List[AIMessage]]:
    """Call the LLM powering the agent."""
    # Ensure prompts are loaded
    await runtime.context.ensure_prompts_loaded()
    
    # Initialize model - use init_chat_model if sufficient, otherwise customize
    model = init_chat_model(runtime.context.model).bind_tools(TOOLS)
    
    # Prepare template variables
    template_vars = {
        "system_time": datetime.now(tz=UTC).isoformat(),
        # Add more template variables as needed
    }
    
    # Use prompt subfolder that matches this node function name
    prompt = runtime.context.prompts["call_model"]  # matches function name
    formatted_messages = prompt.prompt_template.format_messages(**template_vars)
    
    # Combine template and conversation messages
    all_messages = formatted_messages + state["messages"]
    
    # Get model response
    response = cast(AIMessage, await model.ainvoke(all_messages))

    # Handle step limits only if using IsLastStep
    if hasattr(state, "is_last_step") and state["is_last_step"] and response.tool_calls:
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

**For Data Processing/Extraction Agents:**
```python
"""Node functions for the [Agent Name]."""

import logging
from typing import Dict, Any
from langgraph.runtime import Runtime
from langchain.chat_models import init_chat_model

from .context import [AgentName]Context
from .state import [AgentName]State

logger = logging.getLogger(__name__)


async def extract_from_documents(
    state: [AgentName]State, runtime: Runtime[[AgentName]Context]
) -> Dict[str, Any]:
    """Extract structured data from documents."""
    # Ensure prompts are loaded
    await runtime.context.ensure_prompts_loaded()
    
    # Initialize model - customize as needed for complex scenarios
    model = init_chat_model(runtime.context.model, temperature=runtime.context.model_temperature)
    
    filenames = state.get("filenames", [])
    prompts = state.get("prompts", {})
    
    # Processing logic here
    extracts = {}
    
    # Use prompt subfolder that matches this node function name
    prompt = runtime.context.prompts["extract_from_documents"]  # matches function name
    
    # ... processing implementation
    
    return {"extracts": extracts}
```

**Model Initialization Guidelines:**
- Use `init_chat_model()` for simple cases
- For complex model configuration, invoke models directly with custom parameters
- Always match prompt subfolder names to the node function that uses them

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

# Only include truly agent-specific utility functions here
# Avoid creating simple wrapper functions - use library functions directly

def format_documents(docs: list) -> str:
    """Format documents for display - this is a legitimate utility."""
    return "\n".join(f"Doc {i}: {doc.content}" for i, doc in enumerate(docs))

# Examples of what NOT to put here:
# - Model loading functions (use init_chat_model directly)  
# - Simple message text extraction (use message.content directly)
# - Basic type conversions (use built-in functions)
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

1. **Choose State Pattern Based on Agent Type**:
   
   **Conversational Agents**: Use `MessagesState` for chat-based interactions
   ```python
   from langgraph.graph import MessagesState
   from langgraph.managed import IsLastStep
   
   class ConversationalAgentState(MessagesState):
       is_last_step: IsLastStep  # Optional, only if step limits needed
       custom_field: str
   ```
   
   **Data Processing Agents**: Use `TypedDict` for batch processing
   ```python
   from typing_extensions import TypedDict
   
   class ProcessingAgentState(TypedDict):
       filenames: List[str]
       extracts: Dict[str, Any]
       custom_field: str
   ```

2. **State Update Patterns**:
   ```python
   # Return dictionary with state updates
   return {"custom_field": "new_value", "extracts": processed_data}
   ```

3. **IsLastStep Usage**:
   - Only include `IsLastStep` for agents that need step limitations
   - Most data processing agents don't need this
   - Conversational agents with tool access may not need it if they have "freewill" tool access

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
   prompt = runtime.context.prompts["call_model"]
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
langgraph dev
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
2. **Identify Agent Type**: Choose the appropriate pattern:
   - **Conversational Agent**: Chat-based, interactive, responds to user messages
   - **Data Processing Agent**: Batch processing, file extraction, non-conversational
3. **Identify Tools**: What tools does it need?
4. **Design State**: What information must be tracked?
5. **Plan Flow**: How will the agent process requests?

**Agent Type Decision Guide:**
- Use **Conversational patterns** (MessagesState, tool calling) for agents that:
  - Respond to user chat messages
  - Need interactive tool calling with user feedback
  - Require conversation memory
  
- Use **Data Processing patterns** (TypedDict, batch processing) for agents that:
  - Process files or documents in batches
  - Perform extraction or analysis tasks
  - Don't need user interaction during processing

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

In `prompts/[node_function_name]/`:

1. Write `system.txt` with clear instructions
2. Add `human.txt` if needed  
3. Create `response_format.py` for structured output

**⚠️ CRITICAL: Never hardcode prompts in your code. Always use the prompts subfolder and `stromy.utils.prompt_loader`**

**Note**: The prompt subfolder name must **exactly match** the node function that uses it (e.g., `call_model/`, `extract_from_documents/`, `process_data/`).

### Prompt Naming Conventions

**Prompt subfolder names should match the node function that uses them:**

1. **Primary Node Prompt**: Use the exact node function name (e.g., `call_agent_model/`, `call_model/`)
2. **Node-Specific Prompts**: Use the exact node function name (e.g., `scrape_website/`, `reflect/`)
3. **Multiple Prompts in Same Node**: Use `nodeName_specificPurpose/` format (e.g., `extract_validation/`, `extract_summary/`)

**Examples:**
```
utils/prompts/
├── call_agent_model/        # Used by call_agent_model node
├── scrape_website/          # Used by scrape_website tool/node
├── reflect/                 # Used by reflect node
├── validate_info/           # Used by validate_info node
└── extract_detailed/        # Used by extract node for detailed extraction
```

**Benefits of This Convention:**
- **Clear Mapping**: Easy to identify which prompt belongs to which node
- **No Redundancy**: Eliminates repetitive "_prompt" suffixes
- **Maintainable**: Renaming a node function indicates which prompt needs updating
- **Scalable**: Supports multiple prompts per node with clear naming

### Structured Output Guidelines

When using structured output (like `.with_structured_output()`), always define Pydantic models in the appropriate `response_format.py` file:

```python
# prompts/generate_query/response_format.py
from pydantic import BaseModel, Field

class SearchQuery(BaseModel):
    """Search query for document retrieval."""
    query: str = Field(..., description="A focused search query")

# In nodes.py - import from prompt structure  
from ..prompts.generate_query.response_format import SearchQuery
model = init_chat_model(runtime.context.model).with_structured_output(SearchQuery)
```

**Benefits:**
- **Proper Organization**: Pydantic models belong with their prompts
- **Version Control**: Models change with prompts, not code logic
- **Reusability**: Models can be shared across prompt variations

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
    
    # Use configured model (direct initialization)
    model = init_chat_model(runtime.context.model)
    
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
   model = "gpt-4"  # Should use init_chat_model(runtime.context.model)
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
   prompt = runtime.context.prompts["call_model"]  # Might not exist
   
   # DO: Ensure prompts are loaded
   await runtime.context.ensure_prompts_loaded()
   prompt = runtime.context.prompts["call_model"]
   ```

6. **Hardcoded Prompts**:
   ```python
   # DON'T: Hardcode prompts in your code
   system_message = "You are a helpful assistant..."  # Hardcoded
   prompt = ChatPromptTemplate.from_messages([("system", "You are...")])  # Hardcoded
   
   # DON'T: Use fallback prompts in code
   if "query_prompt" not in prompts:
       prompt = ChatPromptTemplate.from_messages([...])  # Fallback
   
   # DO: Use prompt files and dynamic loading with strict requirements
   await runtime.context.ensure_prompts_loaded()
   if "call_model" not in runtime.context.prompts:
       raise RuntimeError("Required prompt 'call_model' not found")
   prompt = runtime.context.prompts["call_model"]
   messages = prompt.prompt_template.format_messages(**template_vars)
   ```

7. **Creating Unnecessary Abstractions**:
   ```python
   # DON'T: Create wrapper functions for simple operations
   def get_message_text(msg): return msg.content  # Unnecessary
   def load_model(name): return init_chat_model(name)  # Unnecessary
   
   # DO: Use library functions directly
   text = message.content
   model = init_chat_model("openai:gpt-4.1")
   ```

## Code Simplicity Principles

### When to Avoid Custom Functions

**Don't create wrapper functions for:**
- Simple attribute access: Use `message.content` instead of `get_message_text(message)`
- Library initialization: Use `init_chat_model("openai:gpt-4.1")` directly
- Basic type operations: Use built-in functions instead of custom converters
- Configuration parsing: Use standard string operations for simple cases

### Keep It Simple Guidelines

1. **Use Standard Library Functions**: Prefer well-known library patterns over custom abstractions
2. **Direct Access**: Access object attributes directly instead of through helper functions
3. **Clear Dependencies**: Make external dependencies visible rather than hiding them
4. **Minimal Abstraction**: Only create functions when they provide genuine value

### When Custom Functions Are Appropriate

- **Domain-specific formatting**: Complex document formatting logic
- **Multi-step operations**: Functions that combine several related operations
- **Business logic**: Agent-specific decision making or processing
- **Error handling**: Functions that add meaningful error handling or validation

## Stromy Framework Architecture

### Complete Codebase Structure

The Stromy framework follows a clear hierarchical structure:

```
stromy/
├── cli/                    # Command-line interface
│   ├── cli.py              # Main CLI with subcommands
│   └── visualize_schema.py # Schema visualization CLI
├── init/                   # Project initialization
│   ├── config.py           # ProjectConfig and DocumentProcessorConfig
│   ├── project_creator.py  # Project structure creation
│   ├── document_processor.py # Document processing logic
│   └── templates/          # Project and configuration templates
│       ├── config/         # Configuration templates
│       │   ├── config.yaml
│       │   ├── issue_analysis.yaml
│       │   ├── media_analysis.yaml
│       │   └── web_sourcing.yaml
│       └── prompts/        # Prompt templates
├── utils/                  # Shared utilities
│   ├── document_loading.py # Metadata-aware document loading
│   ├── template_processing.py # Template variable processing
│   ├── database_operations.py # CSV operations and database handling
│   ├── schema_visualizer.py   # CSV schema visualization with Docker tbls
│   ├── file_operations.py    # File system operations
│   └── prompt_loader.py      # Dynamic prompt loading system
├── agents/                 # LangGraph agents
│   ├── general/           # General-purpose agents
│   │   ├── react_agent/   # Conversational agent with tools
│   │   │   ├── graph.py   # Main LangGraph definition
│   │   │   └── utils/     # Agent-specific utilities
│   │   │       ├── state.py    # ReactAgentState schema
│   │   │       ├── context.py  # ReactAgentContext schema
│   │   │       ├── nodes.py    # Node implementations
│   │   │       ├── tools.py    # Agent tools
│   │   │       └── prompts/    # Prompt subfolders
│   │   ├── retrieval_agent/    # RAG-based retrieval agent
│   │   ├── memory_agent/       # Agent with memory capabilities
│   │   ├── new_simple_agent/   # Simple agent template
│   │   └── data_enrichment_agent/ # Data enrichment processing
│   └── text_miner/        # Text mining agents
│       └── cf_miner/      # Context-free document miner
└── workflows/             # Multi-agent workflows
    ├── issue_analysis/    # Issue analysis workflow
    ├── media_analysis/    # Media analysis workflow
    └── web_sourcing/      # Web sourcing workflow
```

### Schema Visualization System

The schema visualization system provides comprehensive tools to understand and document CSV database structures generated by extraction workflows.

**Core Components:**
- `stromy/utils/schema_visualizer.py` - Main visualization utilities and CSV-to-SQLite conversion
- `stromy/cli/visualize_schema.py` - CLI subcommand for schema visualization

**Key Features:**
- **Schema Analysis**: Automatically detects table structures, data types, and relationships from CSV files
- **Relationship Detection**: Identifies foreign key relationships based on `{table}_id` naming conventions
- **Professional Documentation**: Uses Docker tbls to generate interactive HTML documentation with ER diagrams
- **Visual ER Diagrams**: Creates comprehensive SVG diagrams showing table relationships
- **Individual Table Docs**: Generates detailed documentation for each table with visual representations

**Generated Documentation:**
- **README.md**: Main documentation with table overview and embedded ER diagram
- **schema.svg**: Comprehensive ER diagram showing all table relationships
- **Individual table files**: Detailed .md and .svg files for each table
- **schema.json**: Structured metadata for programmatic access
- **.tbls.yml**: Configuration file with custom titles and descriptions

**Usage:**
```bash
stromy visualize-schema --input db/ --output schema_docs/
```

### Document Processing Architecture

**Core Module: `stromy/utils/document_loading.py`**

Handles metadata-aware document loading with support for various file formats:

- **Metadata Management**: `MetadataPathConfig` manages metadata file location patterns
- **OCR Support**: Optical character recognition for image-based documents
- **Recursive Processing**: `preload_docs()` processes directory trees recursively
- **Format Support**: PDF, DOCX, TXT, and other common document formats

**Usage Pattern:**
```python
from stromy.utils.document_loading import load_multiple_documents, preload_docs

# Load with metadata awareness
documents = await load_multiple_documents(input_path, metadata_config)

# Process directory with OCR
preload_docs(
    input_folder="input_raw/",
    output_folder="input_loaded/",
    do_ocr=True,
    recursive=True
)
```

### Template System Architecture

**Template Location**: `stromy/init/templates/`

**Configuration Templates** (`config/`):
- `config.yaml` - Default configuration template
- `issue_analysis.yaml` - Issue analysis project template
- `media_analysis.yaml` - Media analysis project template  
- `web_sourcing.yaml` - Web sourcing project template

**Project Structure Templates**:
Templates define the complete directory structure for new projects:

```
project_name/
├── input_raw/              # Raw documents
├── input_loaded/           # Processed documents
├── intermediate_output/    # Processing intermediates
├── db/                     # Database and indexes
├── output/                 # Final results
├── prompts/               # AI prompts and schemas
│   ├── prompt_1/          # Configured prompt sets
│   │   ├── system.txt     # System role definition
│   │   ├── human.txt      # Human interaction prompt
│   │   └── response_format.py # Pydantic response schemas
└── config.yaml          # Project configuration
```

**Template Variables**: Managed through `config.yaml` → `prompts.template_variables`

### CLI Architecture Details

**Main CLI**: `stromy/cli/cli.py`

**Command Structure:**
- `cmd_init()` - Creates project structures using `ProjectConfig`
- `cmd_process_docs()` - Processes documents using `DocumentProcessorConfig`
- `cmd_config()` - Manages YAML configuration files (create, validate, show)
- `cmd_visualize_schema()` - Generates interactive database schema visualizations

**Configuration Classes:**

**ProjectConfig** (`stromy/init/config.py`):
```python
@dataclass
class ProjectConfig:
    project_name: str
    base_folder: str = "."
    prompts: List[str] = field(default_factory=lambda: ["prompt_1", "prompt_2", "prompt_3"])
    config: str = "config"  # Template to use
    base_directories: List[str] = field(default_factory=lambda: [
        'input_raw', 'input_loaded', 'output', 'intermediate_output', 'db'
    ])
```

**DocumentProcessorConfig**:
```python
@dataclass
class DocumentProcessorConfig:
    input_folder: str
    output_folder: str
    do_ocr: bool = False
    recursive: bool = False
    do_splits: bool = False
    do_chunks: bool = False
    do_documents: bool = False
```

### LangGraph Integration Patterns

**Current `langgraph.json` Structure:**
```json
{
  "dependencies": ["."],
  "graphs": {
    "react_agent": "stromy.agents.general.react_agent.graph:graph",
    "retrieval_agent": "stromy.agents.general.retrieval_agent.graph:graph",
    "new_simple_agent": "stromy.agents.general.new_simple_agent.graph:graph",
    "memory_agent": "stromy.agents.general.memory_agent.graph:graph",
    "data_enrichment_agent": "stromy.agents.general.data_enrichment_agent.graph:graph",
    "cf_miner": "stromy.agents.text_miner.cf_miner.graph:graph"
  },
  "env": ".env",
  "image_distro": "wolfi"
}
```

**Registration Pattern**: `"agent_name": "module.path.graph:graph"`

### Configuration Management Standards

**YAML Configuration Handling:**
- Use `ProjectConfig` and `DocumentProcessorConfig` dataclasses
- YAML files for persistent configuration with validation
- Validation methods for input checking (`validate_base_folder()`, `validate_templates()`)
- Dry-run modes for testing operations (`--dry-run` flag)

**Error Handling Standards:**
- Comprehensive logging throughout using `logging.getLogger(__name__)`
- Graceful error handling with user-friendly messages
- Proper exception handling with specific error types
- Error boundaries in node functions and tool implementations

### Technical Requirements

**System Requirements:**
- **Python 3.12+** (not 3.8+ as previously documented)
- **Pydantic 2.0+** for data validation and serialization
- **LangGraph** for agent graph definitions
- **Docker** for schema visualization (tbls)

**Key Dependencies:**
- `langgraph` - Core graph framework
- `langchain-core` - Core LangChain functionality  
- `u_loader` - Advanced document processing
- `pypdf` - PDF document handling
- `pyyaml` - YAML configuration files
- `pandas` - Data manipulation for schema visualization

**Package Configuration:**
- Template files packaged via `setuptools` configuration in `pyproject.toml`
- Agent graphs must export a `graph` variable for LangGraph discovery
- Entry points defined for CLI access: `stromy = "stromy.cli.cli:main"`

## Conclusion

These guidelines provide a comprehensive framework for developing high-quality LangGraph agents within the Stromy ecosystem. By following these patterns and practices, you'll create maintainable, efficient, and consistent agents that integrate seamlessly with the broader Stromy framework.

**Key Principles:**
- **Simplicity First**: Use direct library functions when possible
- **Standard Formats**: Follow LangGraph conventions (`provider:model`)  
- **Strict Requirements**: No fallbacks for missing prompts or configurations
- **Proper Organization**: Pydantic models in `response_format.py`, not in code
- **Clear Errors**: Provide helpful error messages when setup is incorrect

Remember to:
- Always test your agents thoroughly
- Follow the established patterns
- Leverage existing utilities without over-abstracting them
- Document your implementations
- Consider error cases and edge conditions
- Keep code simple and readable

For questions or clarifications, refer to the existing React Agent and Retrieval Agent implementations as reference examples.