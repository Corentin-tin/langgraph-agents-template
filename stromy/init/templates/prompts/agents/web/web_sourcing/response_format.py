from pydantic import BaseModel, Field
from typing import List

class SearchQueries(BaseModel):
    """
    Generate diverse search queries for web research.
    Number of queries is configurable via the project settings.
    """
    queries: List[str] = Field(
        description="List of diverse search queries generated from the user input. Each query should approach the topic from a different angle (academic, news, policy, technical, regional, etc.) to ensure comprehensive coverage.",
        min_items=10, 
        max_items=10
    )