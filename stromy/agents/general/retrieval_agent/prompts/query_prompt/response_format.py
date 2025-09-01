"""Response format for query generation in the Retrieval Agent."""

from langchain_core.pydantic_v1 import BaseModel, Field


class SearchQuery(BaseModel):
    """Search query for document retrieval."""

    query: str = Field(
        ...,
        description="A focused search query to retrieve relevant documents that will help answer the user's question"
    )