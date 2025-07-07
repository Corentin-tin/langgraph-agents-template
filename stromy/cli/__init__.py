"""Stromy CLI module.

This module provides command-line interface functionality for Stromy,
including project creation, document processing, and utility functions.
"""

from .cli import main, create_parser

__all__ = [
    'main',
    'create_parser'
]

# Version information
__version__ = '1.0.0'
