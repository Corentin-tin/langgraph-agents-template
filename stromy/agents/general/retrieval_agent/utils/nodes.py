"""Node functions for the Retrieval Agent."""

import logging
from datetime import UTC, datetime
from typing import Dict, List, Literal, cast

from langchain.chat_models import init_chat_model
from langchain_core.documents import Document
from langchain_core.messages import AIMessage, BaseMessage
from langgraph.runtime import Runtime

from .context import RetrievalAgentContext
from .state import RetrievalAgentState
from .retrieval import make_retriever
from .utils import format_docs

logger = logging.getLogger(__name__)


async def generate_query(
    state: RetrievalAgentState, runtime: Runtime[RetrievalAgentContext]
) -> Dict[str, List[str]]:
    """Generate a search query based on the current state and configuration.

    This function analyzes the messages in the state and generates an appropriate
    search query. For the first message, it uses the user's input directly.
    For subsequent messages, it uses a language model to generate a refined query.

    Args:
        state (RetrievalAgentState): The current state containing messages and other information.
        runtime (Runtime[RetrievalAgentContext]): The runtime context with configuration.

    Returns:
        Dict[str, List[str]]: A dictionary with a 'queries' key containing a list of generated queries.
    """
    messages = state["messages"]
    
    if len(messages) == 1:
        # It's the first user question. We will use the input directly to search.
        human_input = messages[-1].content
        return {"queries": [human_input]}
    else:
        # Ensure prompts are loaded
        await runtime.context.ensure_prompts_loaded()
        
        # Use generate_query prompt - must be provided in prompts folder
        if "generate_query" not in runtime.context.prompts:
            raise RuntimeError(
                "No 'generate_query' found in prompts folder. "
                "Please create prompts/generate_query/ with system.txt for query generation."
            )
        
        prompt_template = runtime.context.prompts["generate_query"].prompt_template
        
        # Load SearchQuery from response format
        from ..prompts.generate_query.response_format import SearchQuery
        
        model = init_chat_model(runtime.context.query_model).with_structured_output(SearchQuery)

        # Prepare template variables
        template_vars = {
            "messages": state["messages"],
            "queries": "\n- ".join(state.get("queries", [])),
            "system_time": datetime.now(tz=UTC).isoformat(),
        }

        message_value = await prompt_template.ainvoke(template_vars)
        generated = cast(SearchQuery, await model.ainvoke(message_value))
        
        return {"queries": [generated.query]}


async def retrieve(
    state: RetrievalAgentState, runtime: Runtime[RetrievalAgentContext]
) -> Dict[str, List[Document]]:
    """Retrieve documents based on the latest query in the state.

    This function takes the current state and configuration, uses the latest query
    from the state to retrieve relevant documents using the retriever, and returns
    the retrieved documents.

    Args:
        state (RetrievalAgentState): The current state containing queries and the retriever.
        runtime (Runtime[RetrievalAgentContext]): The runtime context with configuration.

    Returns:
        Dict[str, List[Document]]: A dictionary with a single key "retrieved_docs"
        containing a list of retrieved Document objects.
    """
    if not state.get("queries"):
        logger.warning("No queries found in state for retrieval")
        return {"retrieved_docs": []}
        
    with make_retriever(runtime) as retriever:
        response = await retriever.ainvoke(state["queries"][-1])
        logger.info(f"Retrieved {len(response)} documents for query: {state['queries'][-1]}")
        return {"retrieved_docs": response}


async def respond(
    state: RetrievalAgentState, runtime: Runtime[RetrievalAgentContext]
) -> Dict[str, List[BaseMessage]]:
    """Generate a response based on retrieved documents and conversation history.
    
    Args:
        state (RetrievalAgentState): The current state containing messages and retrieved docs.
        runtime (Runtime[RetrievalAgentContext]): The runtime context with configuration.
        
    Returns:
        Dict[str, List[BaseMessage]]: A dictionary with the model's response message.
    """
    # Ensure prompts are loaded
    await runtime.context.ensure_prompts_loaded()
    
    # Use respond prompt for response generation
    prompt = runtime.context.prompts["respond"]
    model = init_chat_model(runtime.context.response_model)

    # Prepare template variables
    retrieved_docs = format_docs(state.get("retrieved_docs", []))
    template_vars = {
        "retrieved_docs": retrieved_docs,
        "system_time": datetime.now(tz=UTC).isoformat(),
    }
    
    # Format messages using the respond template
    formatted_messages = prompt.prompt_template.format_messages(**template_vars)
    
    # Combine template and conversation messages
    all_messages = formatted_messages + state["messages"]
    
    logger.info(f"Generating response with {len(state.get('retrieved_docs', []))} retrieved documents")

    # Get the model's response
    response = cast(AIMessage, await model.ainvoke(all_messages))

    # Handle the case when it's the last step and the model still wants to use a tool
    if state.get("is_last_step") and hasattr(response, 'tool_calls') and response.tool_calls:
        return {
            "messages": [
                AIMessage(
                    id=response.id,
                    content="Sorry, I could not find a complete answer to your question in the specified number of steps.",
                )
            ]
        }

    # Return the model's response as a list to be added to existing messages
    return {"messages": [response]}


def route_model_output(state: RetrievalAgentState) -> Literal["__end__"]:
    """Route based on model output.
    
    For retrieval agents, we typically end after generating a response.
    This can be extended to support tool calls if needed.
    
    Args:
        state (RetrievalAgentState): The current state of the conversation.
        
    Returns:
        str: The name of the next node to call ("__end__").
    """
    last_message = state["messages"][-1]
    if not isinstance(last_message, AIMessage):
        raise ValueError(
            f"Expected AIMessage in output edges, but got {type(last_message).__name__}"
        )
    
    # For basic retrieval agents, we end after generating a response
    # This can be extended to support tool calls or additional processing
    return "__end__"