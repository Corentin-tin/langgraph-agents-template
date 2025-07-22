from pydantic import BaseModel, Field
from typing import Optional, Literal, List
from datetime import date

class ArticleMetadata(BaseModel):
    title: str = Field(description="The exact title of the article as published")
    authors: List[str] = Field(description="List of all author names. If no authors found, use empty list")
    publication_date: Optional[str] = Field(description="Publication date in YYYY-MM-DD format. If date cannot be determined, use null")
    media_outlet: str = Field(description="The exact name of the media outlet/publication")
    outlet_type: Literal["regional", "national"] = Field(description="Whether the outlet is regional or national in scope")
    region: str = Field(description="Specific region if outlet is regional (e.g., 'California', 'Northeast US'), or 'national' if outlet is national")