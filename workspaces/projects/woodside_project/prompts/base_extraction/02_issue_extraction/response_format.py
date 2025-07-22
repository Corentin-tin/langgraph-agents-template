from pydantic import BaseModel, Field
from typing import Optional, Literal

class Issue(BaseModel):
    title: str = Field(description="A concise title that captures the essence of the issue or the negative press faced by [THE COMPANY] (a few words maximum).")
    description: str = Field(description="A detailed description of the issue or negative press item (one paragraph) with an accent on [THE COMPANY]'s role and implications.")

class IssueAnalysis(BaseModel):
    issues: list[Issue] = Field(description="List of issues or negative press items directly related to [THE COMPANY]. Return all negative press/media coverage items which are directly concerning [THE COMPANY]. The goal is to have an exhaustive view of which troubles and criticism they are facing. If there are more than one issue or negative press items related to [THE COMPANY] in this article, return them as individual items in the issue list. Return an empty array if no significant negative issues, criticism related to [THE COMPANY] are mentioned.")