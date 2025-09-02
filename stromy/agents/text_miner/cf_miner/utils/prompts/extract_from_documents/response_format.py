"""Response format for CF Miner document extraction."""

from pydantic import BaseModel, Field
from typing import Optional, List


class DocumentExtract(BaseModel):
    """Structured extraction from a document."""
    
    # Example fields - customize based on your extraction needs
    title: Optional[str] = Field(None, description="Document title if available")
    summary: Optional[str] = Field(None, description="Brief summary of the document content")
    key_points: Optional[List[str]] = Field(default_factory=list, description="Main points or topics covered")
    entities: Optional[List[str]] = Field(default_factory=list, description="Important entities mentioned")
    
    # Add more fields specific to your extraction requirements
    # Example:
    # dates: Optional[List[str]] = Field(default_factory=list, description="Important dates mentioned")
    # organizations: Optional[List[str]] = Field(default_factory=list, description="Organizations mentioned")
    # locations: Optional[List[str]] = Field(default_factory=list, description="Locations mentioned")