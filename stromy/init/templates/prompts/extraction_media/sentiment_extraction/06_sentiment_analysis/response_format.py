from pydantic import BaseModel, Field
from typing import Optional, Literal, List, Any, Dict

class SentimentAnalysis(BaseModel):
    """
    Schema for sentiment analysis of a company's portrayal in articles.
    """
    sentiment_tone: Literal["Positive", "Neutral", "Negative"] = Field(description="The overall portrayal of [THE COMPANY] in the article.")
    tone_justification: str = Field(description="In 1-2 sentences, explanation of the tone classification with specific quotes or facts from the article.")
    sentiment_score: int = Field(
        description="Rating of sentiment on a scale from -5 to 5, where: -5 (Extremely negative) to 5 (Extremely positive)."
    )
    score_justification: List[str] = Field(description="2-3 specific examples, quotes, or evidence from the article that justify the sentiment score. Should reference exact wording when possible.")
    emotive_language_flags: List[str] = Field(description="Array of words/phrases (between 1 to 8 words) that strongly color the portrayal of [THE COMPANY] and illustrates the sentiment around [THE COMPANY]. Should be left as an empty array if none exist.")
    overall_angle: Literal["Investigative", "Promotional", "Analytical", "Critical", "Balanced", "Speculative", "Other"] = Field(description="One label that best describes the article's stance towards [THE COMPANY].")