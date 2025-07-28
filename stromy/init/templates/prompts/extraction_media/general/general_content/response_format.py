from pydantic import BaseModel, Field
from typing import Optional, Literal

class ArticleAnalysis(BaseModel):
    general_topic: str = Field(description="A single broad category of the article.")
    specific_topic: str = Field(description="A narrower focus within the general topic.")
    summary: str = Field(description="2–4 sentences capturing the article's main point.")
    has_hard_data: bool = Field(description="True if the text cites numbers, statistics, or financial figures; otherwise False.")
    company_relevance: bool = Field(description="True if the article substantially discusses [THE COMPANY] as a central focus; False if [THE COMPANY] is only mentioned in passing or not a primary focus of the article.")
    company_involvement: str = Field(description="ONE sentence explaining how the article involves [THE COMPANY]. If [THE COMPANY] is not covered, leave an empty string.")
    story_event: str = Field(description="If the article narrates a discrete event (merger, lawsuit, leadership change, etc.), describe it in one sentence; otherwise empty string.")