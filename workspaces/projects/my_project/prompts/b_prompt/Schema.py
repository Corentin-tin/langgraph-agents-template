from pydantic import BaseModel, Field
from typing import Optional, Literal
# from datetime import date as dt

class ArticleContentContextSummary(BaseModel):
    """
    Updated version of ArticleContentSummary to include context information.
    """
    general_topic: str = Field(description="The broad topic category of this article.")
    specific_topic: str = Field(description="The specific focus of this article within the general topic. If you can not find the specific topic, return 'Unknown'.")
    few_sentences_summary: str = Field(description="Concise summary of the main point of the article in a few sentences. If you can not find the specific topic, return 'Unknown'.")
    has_hard_data: bool = Field(description="Whether the article contains specific statistics, numbers, or empirical data. If you can not find the information, return False.")
    industry_mentioned: bool = Field(description="Whether the article specifically mentions or discusses the industry of interest. If you can not find the information, return False.")
    industry_link: str = Field(description="How this article relates to the industry of interest, in one sentence. Empty string if industry not mentioned.")
    industry_subtopics: list[str] = Field(description="Specific aspects of the industry that this article addresses. Empty list if industry subtopics not mentioned.")
    updated_context: str = Field(description="The updated context of the article, if any.")

class ArticleContextTracker(BaseModel):
    """
    A model to track the context of the article.
    """
    context_entities: list[str] = Field(description="The list of entities mentioned in the article.")
    context_summary: str = Field(description="The updated context of the article, if any.")