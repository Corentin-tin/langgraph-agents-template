from pydantic import BaseModel, Field
from typing import Optional

class Organization(BaseModel):
    name: str = Field(description="Name of an organisation mentioned in the article, excluding [THE COMPANY] itself; leave an empty array \"\" if none are mentioned")
    is_relevant: bool = Field(description="True when the organisation demonstrably wields material power or influence over [THE COMPANY] OR when [THE COMPANY]'s actions create a significant, article-explicit impact on that organisation; otherwise False")
    relevance_score: int = Field(description="Stakeholder relevance to [THE COMPANY] on a scale of 1 (low) to 10 (critical); use higher values only when the conditions in is_relevant are clearly met")
    relevance_description: str = Field(description="2-3 sentences explaining why this organisation meets (or does not meet) the relevance criteria for [THE COMPANY]")
    context_description: str = Field(description="2-3 sentences describing the context in which the organisation appears in the article and how that context connects to [THE COMPANY]")

class Person(BaseModel):
    name: str = Field(description="Name of an individual mentioned in the article, excluding the author/journalist; leave an empty array \"\" if none are mentioned")
    role: Optional[str] = Field(description="Position or role of the person, if provided in the article; leave blank otherwise")
    is_relevant: bool = Field(description="True ONLY when the person demonstrably wields material power or influence over [THE COMPANY] (e.g., CEO of a key partner, regulator, activist investor) OR when [THE COMPANY]'s actions have a significant, article-explicit impact on that person; otherwise False")
    relevance_score: int = Field(description="Stakeholder relevance to [THE COMPANY] on a scale of 1 (low) to 10 (critical); align the score with the strict relevance definition above")
    relevance_description: str = Field(description="2-3 sentences explaining why this person meets (or does not meet) the relevance criteria for [THE COMPANY]")
    context_description: str = Field(description="2-3 sentences describing the context in which the person appears in the article and how that context connects to [THE COMPANY]")

class Quote(BaseModel):
    speaker: str = Field(description="Person or organisation who delivered the quote; leave an empty array \"\" if there are no quotes in the article")
    text: str = Field(description="The exact quote taken from the article; leave an empty array \"\" if there are no quotes in the article")
    is_relevant: bool = Field(description="True if the quote directly discusses [THE COMPANY], False otherwise")

class SourcesAnalysis(BaseModel):
    organizations: list[Organization] = Field(description="List of organisations mentioned in the article; leave an empty array \"\" if none are mentioned")
    people: list[Person] = Field(description="List of individuals mentioned in the article, excluding the author/journalist; leave an empty array \"\" if none are mentioned")
    quotes: list[Quote] = Field(description="List of direct quotes from the article; leave an empty array \"\" if there are no quotes in the article")