"""
Asset Event Repository Interface
Abstract repository for asset events.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from datetime import datetime
from ..entities.asset_event import AssetEvent


class AssetEventRepository(ABC):
    """
    Abstract repository for asset events.
    Defines the contract for event data access.
    """
    
    @abstractmethod
    def save(self, event: AssetEvent) -> AssetEvent:
        """Save an asset event."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[AssetEvent]:
        """Find an asset event by ID."""
        pass
    
    @abstractmethod
    def find_by_asset_id(self, asset_id: uuid.UUID) -> List[AssetEvent]:
        """Find all events for an asset."""
        pass
    
    @abstractmethod
    def find_by_asset_id_ordered(self, asset_id: uuid.UUID) -> List[AssetEvent]:
        """Find all events for an asset, ordered by date."""
        pass
    
    @abstractmethod
    def find_by_event_type(self, event_type: str) -> List[AssetEvent]:
        """Find events by type."""
        pass
    
    @abstractmethod
    def find_by_severity(self, severity: str) -> List[AssetEvent]:
        """Find events by severity."""
        pass
    
    @abstractmethod
    def find_by_user_id(self, user_id: uuid.UUID) -> List[AssetEvent]:
        """Find events by user."""
        pass
    
    @abstractmethod
    def find_by_correlation_id(self, correlation_id: str) -> List[AssetEvent]:
        """Find events by correlation ID."""
        pass
    
    @abstractmethod
    def find_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[AssetEvent]:
        """Find events within a date range."""
        pass
    
    @abstractmethod
    def find_critical_events(self) -> List[AssetEvent]:
        """Find all critical events."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[AssetEvent]:
        """Find all asset events."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete an asset event."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total asset events."""
        pass
    
    @abstractmethod
    def count_by_asset_id(self, asset_id: uuid.UUID) -> int:
        """Count events for an asset."""
        pass
    
    @abstractmethod
    def count_by_event_type(self, event_type: str) -> int:
        """Count events by type."""
        pass
