"""Node functions for the New Simple Agent."""

import logging
from datetime import UTC, datetime
from typing import Dict, List, Literal, cast

from langchain_core.messages import AIMessage
from langgraph.prebuilt import ToolNode
from langgraph.runtime import Runtime
from langchain.chat_models import init_chat_model

from .context import NewSimpleAgentContext
from .state import NewSimpleAgentState
from .tools import TOOLS

logger = logging.getLogger(__name__)


async def call_model(
    state: NewSimpleAgentState, runtime: Runtime[NewSimpleAgentContext]
) -> Dict[str, List[AIMessage]]:
    """Call the LLM powering the agent."""
    # Ensure prompts are loaded
    await runtime.context.ensure_prompts_loaded()
    
    # Initialize model with tools (use direct LangChain function)
    model = init_chat_model(runtime.context.model).bind_tools(TOOLS)

    # Prepare template variables
    template_vars = {
        "system_time": datetime.now(tz=UTC).isoformat(),
        "my_configurable_param": runtime.context.my_configurable_param,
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
            ],
            "changeme": f"output from call_model. Configured with {runtime.context.my_configurable_param}"
        }

    return {
        "messages": [response], 
        "changeme": f"output from call_model. Configured with {runtime.context.my_configurable_param}"
    }


def route_model_output(state: NewSimpleAgentState) -> Literal["__end__", "tools"]:
    """Route based on model output."""
    last_message = state["messages"][-1]
    if not isinstance(last_message, AIMessage):
        raise ValueError(f"Expected AIMessage, got {type(last_message).__name__}")
    
    if not last_message.tool_calls:
        return "__end__"
    return "tools"


# Initialize tool node
tools_node = ToolNode(TOOLS)