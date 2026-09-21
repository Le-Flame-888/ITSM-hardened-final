"""
Inventory Sync Repository Interface
Abstract repository for inventory sync operations.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from ..entities.inventory_sync import InventorySync


class InventorySyncRepository(ABC):
    """
    Abstract repository for inventory sync operations.
    Defines the contract for sync data access.
    """
    
    @abstractmethod
    def save(self, sync: InventorySync) -> InventorySync:
        """Save an inventory sync operation."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[InventorySync]:
        """Find an inventory sync by ID."""
        pass
    
    @abstractmethod
    def find_by_type(self, sync_type: str) -> List[InventorySync]:
        """Find all inventory syncs by type."""
        pass
    
    @abstractmethod
    def find_by_status(self, status: str) -> List[InventorySync]:
        """Find all inventory syncs by status."""
        pass
    
    @abstractmethod
    def find_by_user(self, user_id: uuid.UUID) -> List[InventorySync]:
        """Find all inventory syncs started by a user."""
        pass
    
    @abstractmethod
    def find_active_syncs(self) -> List[InventorySync]:
        """Find all active (in progress) sync operations."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[InventorySync]:
        """Find all inventory sync operations."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete an inventory sync operation."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total inventory sync operations."""
        pass
