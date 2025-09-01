"""Node functions for the React Agent."""

import logging
from datetime import UTC, datetime
from typing import Dict, List, Literal, cast

from langchain_core.messages import AIMessage
from langgraph.prebuilt import ToolNode
from langgraph.runtime import Runtime

from .context import ReactAgentContext
from .state import ReactAgentState
from .tools import TOOLS
from .utils import load_chat_model

logger = logging.getLogger(__name__)


async def call_model(
    state: ReactAgentState, runtime: Runtime[ReactAgentContext]
) -> Dict[str, List[AIMessage]]:
    """Call the LLM powering our agent.

    This function prepares the prompt, initializes the model, and processes the response.

    Args:
        state (ReactAgentState): The current state of the conversation.
        runtime: The runtime context containing configuration.

    Returns:
        dict: A dictionary containing the model's response message.
    """
    # Ensure prompts are loaded asynchronously
    await runtime.context.ensure_prompts_loaded()
    
    # Initialize the model with tool binding. Change the model or add more tools here.
    model = load_chat_model(runtime.context.model).bind_tools(TOOLS)

    # Prepare template variables
    template_vars = {
        "system_time": datetime.now(tz=UTC).isoformat()
    }
    
    # Format messages using the main_prompt template
    prompt = runtime.context.prompts["main_prompt"]
    formatted_messages = prompt.prompt_template.format_messages(**template_vars)
    
    # Add conversation messages to the formatted messages
    all_messages = formatted_messages + state["messages"]
    
    # Log the formatted messages for visibility
    logger.info(f"Using formatted messages with {len(formatted_messages)} template messages")

    # Get the model's response
    response = cast(
        AIMessage,
        await model.ainvoke(all_messages),
    )

    # Handle the case when it's the last step and the model still wants to use a tool
    if state["is_last_step"] and response.tool_calls:
        return {
            "messages": [
                AIMessage(
                    id=response.id,
                    content="Sorry, I could not find an answer to your question in the specified number of steps.",
                )
            ]
        }

    # Return the model's response as a list to be added to existing messages
    return {"messages": [response]}


def route_model_output(state: ReactAgentState) -> Literal["__end__", "tools"]:
    """Determine the next node based on the model's output.

    This function checks if the model's last message contains tool calls.

    Args:
        state (ReactAgentState): The current state of the conversation.

    Returns:
        str: The name of the next node to call ("__end__" or "tools").
    """
    last_message = state["messages"][-1]
    if not isinstance(last_message, AIMessage):
        raise ValueError(
            f"Expected AIMessage in output edges, but got {type(last_message).__name__}"
        )
    # If there is no tool call, then we finish
    if not last_message.tool_calls:
        return "__end__"
    # Otherwise we execute the requested actions
    return "tools"


# Create the tool node
tools_node = ToolNode(TOOLS)