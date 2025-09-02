"""Node functions for the Memory Agent."""

import asyncio
import logging
from datetime import datetime
from typing import cast

from langchain.chat_models import init_chat_model
from langgraph.graph import END
from langgraph.runtime import Runtime
from langgraph.store.base import BaseStore

from .tools import upsert_memory
from .state import MemoryAgentState
from .context import MemoryAgentContext

logger = logging.getLogger(__name__)


async def call_model(state: MemoryAgentState, runtime: Runtime[MemoryAgentContext]) -> dict:
    """Extract the user's state from the conversation and update the memory."""
    # Ensure prompts are loaded
    await runtime.context.ensure_prompts_loaded()
    
    user_id = runtime.context.user_id
    model = runtime.context.model

    # Initialize the language model
    llm = init_chat_model(model=model)

    # Retrieve the most recent memories for context
    memories = await cast(BaseStore, runtime.store).asearch(
        ("memories", user_id),
        query=str([m.content for m in state.messages[-3:]]),
        limit=10,
    )

    # Format memories for inclusion in the prompt
    formatted = "\n".join(
        f"[{mem.key}]: {mem.value} (similarity: {mem.score})" for mem in memories
    )
    if formatted:
        formatted = f"""
<memories>
{formatted}
</memories>"""

    # Get the system prompt from loaded prompts and format it
    call_model_prompt = runtime.context.prompts["call_model"]
    sys = call_model_prompt.system_prompt.format(
        user_info=formatted, 
        time=datetime.now().isoformat()
    )

    # Invoke the language model with the prepared prompt and tools
    # "bind_tools" gives the LLM the JSON schema for all tools in the list so it knows how
    # to use them.
    msg = await llm.bind_tools([upsert_memory]).ainvoke(
        [{"role": "system", "content": sys}, *state.messages]
    )
    return {"messages": [msg]}


async def store_memory(state: MemoryAgentState, runtime: Runtime[MemoryAgentContext]):
    """Store memories from tool calls."""
    # Extract tool calls from the last message
    tool_calls = getattr(state.messages[-1], "tool_calls", [])

    # Concurrently execute all upsert_memory calls
    saved_memories = await asyncio.gather(
        *(
            upsert_memory(
                **tc["args"],
                user_id=runtime.context.user_id,
                store=cast(BaseStore, runtime.store),
            )
            for tc in tool_calls
        )
    )

    # Format the results of memory storage operations
    # This provides confirmation to the model that the actions it took were completed
    results = [
        {
            "role": "tool",
            "content": mem,
            "tool_call_id": tc["id"],
        }
        for tc, mem in zip(tool_calls, saved_memories)
    ]
    return {"messages": results}


def route_message(state: MemoryAgentState):
    """Determine the next step based on the presence of tool calls."""
    msg = state.messages[-1]
    if getattr(msg, "tool_calls", None):
        # If there are tool calls, we need to store memories
        return "store_memory"
    # Otherwise, finish; user can send the next message
    return END