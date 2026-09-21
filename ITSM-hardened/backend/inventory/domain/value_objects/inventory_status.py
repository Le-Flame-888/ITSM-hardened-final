"""
Inventory Status Value Object
Represents the status of an inventory item.
"""

from enum import Enum


class InventoryStatus(Enum):
    """Inventory status enumeration."""
    PENDING = 'pending'
    DISCOVERED = 'discovered'
    VALIDATED = 'validated'
    SYNCED = 'synced'
    ERROR = 'error'
    
    CHOICES = [
        (PENDING, 'Pending'),
        (DISCOVERED, 'Discovered'),
        (VALIDATED, 'Validated'),
        (SYNCED, 'Synced'),
        (ERROR, 'Error'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'InventoryStatus':
        """Create InventoryStatus from string."""
        for status in cls:
            if status.value == value:
                return status
        raise ValueError(f"Invalid inventory status: {value}")
