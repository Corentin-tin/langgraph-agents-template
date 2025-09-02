"""State definitions for the CF Miner Agent."""

from __future__ import annotations
from typing_extensions import TypedDict, List, Dict, Any, Optional


class CFMinerState(TypedDict):
    """Complete state for data processing CF Miner Agent."""
    
    # Core processing state
    filenames: List[str]
    prompts: Dict[str, Any] 
    extracts: Dict[str, Any]
    errors: List[tuple]  # (error_type, error_message)
    
    # CF Miner specific state fields
    results: Optional[Dict[str, Any]]  # Processing results
    database_extracts: Optional[Dict[str, Any]]  # Database-formatted extracts