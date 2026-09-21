"""
Assignment Status Value Object
Represents the status of an asset assignment.
"""

from enum import Enum


class AssignmentStatus(Enum):
    """Assignment status enumeration."""
    PENDING = 'pending'
    ACTIVE = 'active'
    SUSPENDED = 'suspended'
    RETURNED = 'returned'
    TRANSFERRED = 'transferred'
    CANCELLED = 'cancelled'
    
    CHOICES = [
        (PENDING, 'Pending'),
        (ACTIVE, 'Active'),
        (SUSPENDED, 'Suspended'),
        (RETURNED, 'Returned'),
        (TRANSFERRED, 'Transferred'),
        (CANCELLED, 'Cancelled'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'AssignmentStatus':
        """Create AssignmentStatus from string."""
        for status in cls:
            if status.value == value:
                return status
        raise ValueError(f"Invalid assignment status: {value}")
    
    def is_terminal(self) -> bool:
        """Check if status is terminal (no further transitions possible)."""
        return self in [self.RETURNED, self.CANCELLED]
    
    def can_be_cancelled(self) -> bool:
        """Check if assignment can be cancelled."""
        return self in [self.PENDING, self.ACTIVE]
    
    def can_be_returned(self) -> bool:
        """Check if assignment can be returned."""
        return self == self.ACTIVE
