"""
Data adapters for rail travel information.
Clean adapter layer for switching between mock and real data sources.
"""

from .base_adapter import BaseRailAdapter
from .mock_adapter import MockUKRailAdapter

__all__ = ["BaseRailAdapter", "MockUKRailAdapter"]
