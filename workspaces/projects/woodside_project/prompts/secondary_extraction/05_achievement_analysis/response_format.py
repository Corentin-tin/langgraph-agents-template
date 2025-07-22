from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class Timeline(BaseModel):
    date: str = Field(description="Specific date or timeframe when an event related to the achievement occurred. Leave an empty string if no specific dates are mentioned.")
    event: str = Field(description="Description of what happened at this time.")

class Stakeholder(BaseModel):
    name: str = Field(description="Name of the stakeholder associated with this positive element.")
    type: Literal["customer", "regulator", "employee", "investor", "partner", "public", "competitor", "other"] = Field(description="Category of the stakeholder.")
    role: str = Field(description="Role of the stakeholder in relation to the achievement (e.g., beneficiary, collaborator, endorser).")

class BusinessAdvantage(BaseModel):
    type: Literal["financial", "reputational", "competitive", "market", "customer", "talent", "leadership", "innovation", "sustainability", "operational"] = Field(description="Category of business advantage.")
    description: str = Field(description="Specific description of the advantage based on the article content.")
    impact: Literal["High", "Medium", "Low"] = Field(description="Impact level of this business advantage.")

class Significance(BaseModel):
    level: Literal["Major", "High", "Medium", "Modest"] = Field(
        description="How significant this positive element is for [THE COMPANY]. Major: transformative achievement, exceptional recognition, industry-changing innovation. High: significant milestone, substantial praise, notable competitive advantage. Medium: positive development, good press, acknowledged improvement. Modest: minor achievement, passing praise with limited impact."
    )
    explanation: str = Field(description="Brief explanation for this significance rating.")

class DetailedAchievementAnalysis(BaseModel):
    title: str = Field(description="A concise title that captures the essence of the positive element or achievement (2-7 words maximum).")
    description: str = Field(description="A detailed description of the achievement, praise, or positive coverage (2-4 sentences).")
    significance: Significance = Field(description="Assessment of how significant this achievement is for [THE COMPANY].")
    timeline: List[Timeline] = Field(description="List of dates or timeframes mentioned in relation to this achievement, including when it occurred, development stages, and future projections if mentioned.")
    stakeholders: List[Stakeholder] = Field(description="List of stakeholders directly associated with this positive element, including their roles. You MUST EXCLUDE [THE COMPANY] from this list.")
    business_advantages: List[BusinessAdvantage] = Field(description="List of potential and concrete business benefits this positive element provides for [THE COMPANY].")