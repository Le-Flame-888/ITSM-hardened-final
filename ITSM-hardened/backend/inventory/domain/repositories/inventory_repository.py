"""
Inventory Repository Interface
Abstract repository for inventory items.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from ..entities.inventory_item import InventoryItem


class InventoryRepository(ABC):
    """
    Abstract repository for inventory items.
    Defines the contract for inventory data access.
    """
    
    @abstractmethod
    def save(self, inventory_item: InventoryItem) -> InventoryItem:
        """Save an inventory item."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[InventoryItem]:
        """Find an inventory item by ID."""
        pass
    
    @abstractmethod
    def find_by_serial_number(self, serial_number: str) -> Optional[InventoryItem]:
        """Find an inventory item by serial number."""
        pass
    
    @abstractmethod
    def find_by_asset_tag(self, asset_tag: str) -> Optional[InventoryItem]:
        """Find an inventory item by asset tag."""
        pass
    
    @abstractmethod
    def find_by_mac_address(self, mac_address: str) -> Optional[InventoryItem]:
        """Find an inventory item by MAC address."""
        pass
    
    @abstractmethod
    def find_by_sync_id(self, sync_id: uuid.UUID) -> List[InventoryItem]:
        """Find all inventory items for a sync operation."""
        pass
    
    @abstractmethod
    def find_by_status(self, status: str) -> List[InventoryItem]:
        """Find all inventory items with a specific status."""
        pass
    
    @abstractmethod
    def find_pending_validation(self) -> List[InventoryItem]:
        """Find all inventory items pending validation."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[InventoryItem]:
        """Find all inventory items."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete an inventory item."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total inventory items."""
        pass
    
    @abstractmethod
    def count_by_status(self, status: str) -> int:
        """Count inventory items by status."""
        pass
