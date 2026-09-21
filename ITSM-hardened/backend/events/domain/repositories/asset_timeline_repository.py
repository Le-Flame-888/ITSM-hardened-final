"""
Asset Timeline Repository Interface
Abstract repository for asset timelines.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from ..entities.asset_timeline import AssetTimeline


class AssetTimelineRepository(ABC):
    """
    Abstract repository for asset timelines.
    Defines the contract for timeline data access.
    """
    
    @abstractmethod
    def save(self, timeline: AssetTimeline) -> AssetTimeline:
        """Save an asset timeline."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[AssetTimeline]:
        """Find an asset timeline by ID."""
        pass
    
    @abstractmethod
    def find_by_asset_id(self, asset_id: uuid.UUID) -> Optional[AssetTimeline]:
        """Find timeline for an asset."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[AssetTimeline]:
        """Find all asset timelines."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete an asset timeline."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total asset timelines."""
        pass
