"""
Arize AX tracing setup for LangGraph agents.

This module provides OpenTelemetry-based tracing using Arize AX
for observability and debugging of LangGraph agent executions.

Usage:
    from src.utils.tracing import setup_tracing

    # Call once at application startup
    setup_tracing()

    # Then run your agents as normal
    from src.agents.general.react_agent import graph
    result = graph.invoke({"messages": [("user", "Hello!")]})
"""

import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Track if tracing has been initialized
_tracing_initialized = False


def setup_tracing(
    space_id: Optional[str] = None,
    api_key: Optional[str] = None,
    project_name: Optional[str] = None,
    endpoint: Optional[str] = None,
) -> bool:
    """
    Initialize Arize AX tracing for LangGraph agents.

    This function sets up OpenTelemetry instrumentation to capture
    all LangChain/LangGraph operations and send them to Arize AX.

    Args:
        space_id: Arize space ID (or set ARIZE_SPACE_ID env var)
        api_key: Arize API key (or set ARIZE_API_KEY env var)
        project_name: Project name for organizing traces
                     (or set ARIZE_PROJECT_NAME env var, default: "langgraph-agents")
        endpoint: Custom OTLP endpoint for regional deployments
                 (e.g., "https://otlp.eu-west-1a.arize.com/v1" for EU)

    Returns:
        bool: True if tracing was successfully initialized, False otherwise

    Example:
        >>> from src.utils.tracing import setup_tracing
        >>> setup_tracing()  # Uses environment variables
        True
        >>> # Now run your agents - traces will be sent to Arize AX
    """
    global _tracing_initialized

    # Prevent double initialization
    if _tracing_initialized:
        logger.debug("Tracing already initialized, skipping")
        return True

    # Get credentials from environment if not provided
    space_id = space_id or os.getenv("ARIZE_SPACE_ID")
    api_key = api_key or os.getenv("ARIZE_API_KEY")
    project_name = project_name or os.getenv("ARIZE_PROJECT_NAME", "langgraph-agents")

    # Check if credentials are available
    if not api_key:
        logger.debug("ARIZE_API_KEY not set, tracing disabled")
        return False

    if not space_id:
        logger.warning("ARIZE_SPACE_ID not set, tracing disabled")
        return False

    try:
        from openinference.instrumentation.langchain import LangChainInstrumentor
        from arize.otel import register

        # Build registration kwargs
        register_kwargs = {
            "space_id": space_id,
            "api_key": api_key,
            "project_name": project_name,
        }

        # Add custom endpoint if specified
        if endpoint:
            register_kwargs["endpoint"] = endpoint

        # Register with Arize and get tracer provider
        tracer_provider = register(**register_kwargs)

        # Instrument LangChain (this also covers LangGraph)
        LangChainInstrumentor().instrument(tracer_provider=tracer_provider)

        _tracing_initialized = True
        logger.info(f"Arize AX tracing enabled for project: {project_name}")
        return True

    except ImportError as e:
        logger.warning(
            f"Tracing dependencies not installed: {e}. "
            "Install with: uv add openinference-instrumentation-langchain arize-otel"
        )
        return False
    except Exception as e:
        logger.error(f"Failed to initialize Arize tracing: {e}")
        return False


def is_tracing_enabled() -> bool:
    """Check if tracing has been initialized.

    Returns:
        bool: True if tracing is active, False otherwise
    """
    return _tracing_initialized
