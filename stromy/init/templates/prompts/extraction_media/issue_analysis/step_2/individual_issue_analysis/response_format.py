from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import date

class Timeline(BaseModel):
    event_date: str = Field(description="Specific date or timeframe when an event related to the issue occurred.")
    iso_date: date = Field(description="Same date expressed in strict YYYY-MM-DD format.")
    event: str = Field(description="Description of the specific event that happened on this date.")

class Stakeholder(BaseModel):
    name: str = Field(description="Name of the stakeholder involved in or affected by the issue. Leave an empty array \"\" if no specific stakeholders are mentioned in relation with this issue. Do NOT include [THE COMPANY] in this list.")
    type: Literal["customer", "regulator", "employee", "investor", "partner", "public", "other", ""] = Field(description="Category of the stakeholder. Leave an empty array \"\" if no specific stakeholders are mentioned in relation with this issue.")
    role: str = Field(description="2 sentences description of the role of the stakeholder in the issue. Leave an empty array \"\" if no specific stakeholders are mentioned in relation with this issue.")

class BusinessImplication(BaseModel):
    type: Literal["financial", "reputational", "regulatory", "operational", "market", "customer"] = Field(description="Category of business implication.")
    description: str = Field(description="Specific description of the implication based on the article content.")
    severity: Literal["High", "Medium", "Low"] = Field(description="Severity level of this business implication.")

class Criticality(BaseModel):
    level: Literal["Critical", "High", "Medium", "Low"] = Field(description="How critical this issue is for [THE COMPANY]. Critical: major scandal, significant legal action, executive misconduct, major product failure. High: regulatory issues, moderate legal concerns, notable public criticism. Medium: operational problems, minor controversies, negative but limited public attention. Low: minor issues, passing criticism with limited impact.")
    explanation: str = Field(description="Brief explanation for this criticality rating.")

class DetailedIssueAnalysis(BaseModel):
    title: str = Field(description="A concise title that captures the essence of the issue (a few words maximum).")
    description: str = Field(description="A detailed description of the issue or negative press item (one paragraph).")
    criticality: Criticality
    timeline: list[Timeline] = Field(description="List of dates or timeframes mentioned in relation to this issue, including when the issue began, key developments, and current status if mentioned.")
    stakeholders: list[Stakeholder] = Field(description="List of stakeholders directly impacted by or involved in this issue, including their roles.")
    business_implications: list[BusinessImplication] = Field(description="List of potential business consequences this issue poses for [THE COMPANY].")