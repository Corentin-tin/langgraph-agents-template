from pydantic import BaseModel, Field
from typing import List, Optional

class Achievement(BaseModel):
    """
    Class representing a basic achievement or positive element identified in a document.
    
    Attributes:
        title (str): A concise title that captures the essence of the achievement.
        description (str): A detailed description of the achievement.
    """
    title: str = Field(description="A concise title that captures the essence of the positive element or achievement (5-7 words maximum).")
    description: str = Field(description="A detailed description of the achievement, praise, or positive coverage (one paragraph).")

class AchievementExtraction(BaseModel):
    """
    Class representing a collection of achievements identified in a document.
    
    Attributes:
        achievements (list[Achievement]): List of achievements or positive elements directly related to the company.
    """
    achievements: List[Achievement] = Field(description="List of positive elements, achievements, praise, or favorable coverage directly related to [THE COMPANY]. Return all positive elements which directly concern [THE COMPANY]. The goal is to have an exhaustive view of their successes and accomplishments. If there are more than one achievement or positive element related to [THE COMPANY] in this article, return them as individual items in the achievement list. Return an empty array if no significant positive elements related to [THE COMPANY] are mentioned.")