"""Node functions for the Data Enrichment Agent."""

import json
import logging
from datetime import UTC, datetime
from typing import Any, Dict, List, Literal, Optional, cast

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langgraph.prebuilt import ToolNode
from langgraph.runtime import Runtime

from .context import DataEnrichmentAgentContext
from .state import DataEnrichmentAgentState
from .tools import TOOLS, search, scrape_website
from .prompts.call_agent_model.response_format import InfoIsSatisfactory
from langchain.chat_models import init_chat_model

logger = logging.getLogger(__name__)


async def call_agent_model(
    state: DataEnrichmentAgentState, runtime: Runtime[DataEnrichmentAgentContext]
) -> Dict[str, Any]:
    """Call the primary Language Model (LLM) to decide on the next research action.

    This asynchronous function performs the following steps:
    1. Initializes configuration and sets up the 'Info' tool, which is the user-defined extraction schema.
    2. Prepares the prompt and message history for the LLM.
    3. Initializes and configures the LLM with available tools.
    4. Invokes the LLM and processes its response.
    5. Handles the LLM's decision to either continue research or submit final info.
    """
    # Ensure prompts are loaded
    await runtime.context.ensure_prompts_loaded()

    # Validate required fields are present
    if not state.get("extraction_schema") or not state.get("topic"):
        error_msg = (
            "Error: This agent requires 'topic' and 'extraction_schema' to be set in the state. "
            "Please provide the research topic and the JSON schema for information extraction."
        )
        logger.error(f"Configuration validation failed: Missing required state fields")
        return {
            "messages": [
                AIMessage(
                    content=error_msg
                )
            ]
        }

    # Define the 'Info' tool, which is the user-defined extraction schema
    info_tool = {
        "name": "Info",
        "description": "Call this when you have gathered all the relevant info",
        "parameters": state["extraction_schema"],
    }

    # Format the prompt using the loaded call_agent_model template
    prompt = runtime.context.prompts["call_agent_model"]
    template_vars = {
        "info": json.dumps(state["extraction_schema"], indent=2),
        "topic": state["topic"],
    }

    # Create the messages list with the formatted prompt and the previous messages
    formatted_messages = prompt.prompt_template.format_messages(**template_vars)
    messages = formatted_messages + state["messages"]

    # Initialize the raw model with the provided configuration and bind the tools
    raw_model = init_chat_model(runtime.context.model)
    model = raw_model.bind_tools([search, scrape_website, info_tool], tool_choice="any")
    response = cast(AIMessage, await model.ainvoke(messages))

    # Initialize info to None
    info = None

    # Check if the response has tool calls
    if response.tool_calls:
        for tool_call in response.tool_calls:
            if tool_call["name"] == "Info":
                info = tool_call["args"]
                break
    if info is not None:
        # The agent is submitting their answer;
        # ensure it isn't erroneously attempting to simultaneously perform research
        response.tool_calls = [
            next(tc for tc in response.tool_calls if tc["name"] == "Info")
        ]
    response_messages: List[BaseMessage] = [response]
    if not response.tool_calls:  # If LLM didn't respect the tool_choice
        response_messages.append(
            HumanMessage(content="Please respond by calling one of the provided tools.")
        )
    return {
        "messages": response_messages,
        "info": info,
        # Add 1 to the step count
        "loop_step": 1,
    }


async def reflect(
    state: DataEnrichmentAgentState, runtime: Runtime[DataEnrichmentAgentContext]
) -> Dict[str, Any]:
    """Validate the quality of the data enrichment agent's output.

    This asynchronous function performs the following steps:
    1. Prepares the initial prompt using the main prompt template.
    2. Constructs a message history for the model.
    3. Prepares a checker prompt to evaluate the presumed info.
    4. Initializes and configures a language model with structured output.
    5. Invokes the model to assess the quality of the gathered information.
    6. Processes the model's response and determines if the info is satisfactory.
    """
    # Ensure prompts are loaded
    await runtime.context.ensure_prompts_loaded()

    # Use the loaded prompt template
    prompt = runtime.context.prompts["call_agent_model"]
    template_vars = {
        "info": json.dumps(state["extraction_schema"], indent=2),
        "topic": state["topic"],
    }
    formatted_messages = prompt.prompt_template.format_messages(**template_vars)

    last_message = state["messages"][-1]
    if not isinstance(last_message, AIMessage):
        raise ValueError(
            f"{reflect.__name__} expects the last message in the state to be an AI message with tool calls."
            f" Got: {type(last_message)}"
        )
    messages = formatted_messages + state["messages"][:-1]
    presumed_info = state["info"]
    
    # Get the reflect prompt from context
    reflect_prompt = runtime.context.prompts["reflect"]
    
    # Format the reflect prompt with template variables
    template_vars = {
        "presumed_info": json.dumps(presumed_info or {}, indent=2)
    }
    
    reflect_messages = reflect_prompt.prompt_template.format_messages(**template_vars)
    # Add the formatted reflect message as a human message
    messages.append(HumanMessage(content=reflect_messages[0].content))
    
    raw_model = init_chat_model(runtime.context.model)
    bound_model = raw_model.with_structured_output(InfoIsSatisfactory)
    response = cast(InfoIsSatisfactory, await bound_model.ainvoke(messages))
    
    if response.is_satisfactory and presumed_info:
        return {
            "info": presumed_info,
            "messages": [
                ToolMessage(
                    tool_call_id=last_message.tool_calls[0]["id"],
                    content="\n".join(response.reason),
                    name="Info",
                    additional_kwargs={"artifact": response.model_dump()},
                    status="success",
                )
            ],
            # Reset reflection attempts counter on successful reflection
            "reflection_attempts": 0,
        }
    else:
        return {
            "messages": [
                ToolMessage(
                    tool_call_id=last_message.tool_calls[0]["id"],
                    content=f"Unsatisfactory response:\n{response.improvement_instructions}",
                    name="Info",
                    additional_kwargs={"artifact": response.model_dump()},
                    status="error",
                )
            ],
            # Increment reflection attempts counter
            "reflection_attempts": 1,
        }


def route_after_agent(
    state: DataEnrichmentAgentState,
) -> Literal["reflect", "tools", "call_agent_model", "__end__"]:
    """Schedule the next node after the agent's action.

    This function determines the next step in the research process based on the
    last message in the state. It handles the following scenarios:

    1. Error recovery: If the last message is unexpectedly not an AIMessage.
    2. Configuration errors: If the agent returns an error message without tool calls.
    3. Info submission: If the agent has called the "Info" tool to submit findings.
    4. Continued research: If the agent has called any other tool.
    """
    last_message = state["messages"][-1]

    # If for some reason the last message is not an AIMessage (due to a bug or unexpected behavior elsewhere in the code),
    # it ensures the system doesn't crash but instead tries to recover by calling the agent model again.
    if not isinstance(last_message, AIMessage):
        return "call_agent_model"
    
    # Check if this is an error message without tool calls (configuration error)
    if not last_message.tool_calls:
        # Check if this is a configuration error by looking at the content
        if last_message.content and "Error:" in last_message.content:
            logger.error(f"Configuration error encountered: {last_message.content}")
            return "__end__"  # Terminate the graph for configuration errors
        else:
            # Non-error message without tool calls - this shouldn't happen in normal operation
            logger.warning("Agent returned message without tool calls and without error indication")
            return "__end__"  # Terminate to prevent infinite loops
    
    # If the "Info" tool was called, then the model provided its extraction output. Reflect on the result
    if last_message.tool_calls[0]["name"] == "Info":
        return "reflect"
    # The last message is a tool call that is not "Info" (extraction output)
    else:
        return "tools"


def route_after_checker(
    state: DataEnrichmentAgentState, runtime: Runtime[DataEnrichmentAgentContext]
) -> Literal["__end__", "call_agent_model"]:
    """Schedule the next node after the checker's evaluation.

    This function determines whether to continue the research process or end it
    based on the checker's evaluation and the current state of the research.
    """
    last_message = state["messages"][-1]

    # Check if we've exceeded the maximum number of overall loops
    if state["loop_step"] >= runtime.context.max_loops:
        logger.info(f"Reached maximum loops ({runtime.context.max_loops}), terminating")
        return "__end__"
        
    # Check if we've exceeded the maximum reflection attempts for the current info
    if state["reflection_attempts"] >= runtime.context.max_reflection_attempts:
        logger.info(f"Reached maximum reflection attempts ({runtime.context.max_reflection_attempts}), accepting current result")
        return "__end__"

    # If no info was provided, continue with the agent
    if not state["info"]:
        return "call_agent_model"
        
    # Validate the last message type
    if not isinstance(last_message, ToolMessage):
        raise ValueError(
            f"{route_after_checker.__name__} expected a tool message. Received: {type(last_message)}."
        )
    
    # If reflection was unsatisfactory, continue research (but within limits)
    if last_message.status == "error":
        logger.info(f"Reflection unsatisfactory (attempt {state['reflection_attempts']}), continuing research")
        return "call_agent_model"
    
    # Reflection was satisfactory, end the process
    logger.info("Reflection satisfactory, completing research")
    return "__end__"


# Initialize tool node
tools_node = ToolNode(TOOLS)