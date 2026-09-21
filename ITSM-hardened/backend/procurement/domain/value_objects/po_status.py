"""
Purchase Order Status Value Object
Represents the status of a purchase order.
"""

from enum import Enum


class POStatus(Enum):
    """Purchase order status enumeration."""
    DRAFT = 'draft'
    SUBMITTED = 'submitted'
    APPROVED = 'approved'
    REJECTED = 'rejected'
    ORDERED = 'ordered'
    PARTIALLY_RECEIVED = 'partially_received'
    RECEIVED = 'received'
    CANCELLED = 'cancelled'
    
    CHOICES = [
        (DRAFT, 'Draft'),
        (SUBMITTED, 'Submitted'),
        (APPROVED, 'Approved'),
        (REJECTED, 'Rejected'),
        (ORDERED, 'Ordered'),
        (PARTIALLY_RECEIVED, 'Partially Received'),
        (RECEIVED, 'Received'),
        (CANCELLED, 'Cancelled'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'POStatus':
        """Create POStatus from string."""
        for status in cls:
            if status.value == value:
                return status
        raise ValueError(f"Invalid purchase order status: {value}")
    
    def can_be_cancelled(self) -> bool:
        """Check if PO can be cancelled."""
        return self in [self.DRAFT, self.SUBMITTED, self.APPROVED, self.ORDERED]
    
    def is_terminal(self) -> bool:
        """Check if status is terminal (no further transitions possible)."""
        return self in [self.RECEIVED, self.CANCELLED, self.REJECTED]
