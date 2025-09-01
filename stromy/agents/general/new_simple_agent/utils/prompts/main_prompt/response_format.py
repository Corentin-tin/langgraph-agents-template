"""Response format schemas for the New Simple Agent main prompt."""

from langchain_core.pydantic_v1 import BaseModel, Field


class AgentResponse(BaseModel):
    """Response format for the new simple agent."""
    result: str = Field(..., description="The agent's response to the user query")
    status: str = Field(default="completed", description="Status of the request processing")