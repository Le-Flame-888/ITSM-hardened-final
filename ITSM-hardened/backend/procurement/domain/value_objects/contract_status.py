"""
Contract Status Value Object
Represents the status of a procurement contract.
"""

from enum import Enum


class ContractStatus(Enum):
    """Contract status enumeration."""
    DRAFT = 'draft'
    PENDING_APPROVAL = 'pending_approval'
    ACTIVE = 'active'
    EXPIRED = 'expired'
    TERMINATED = 'terminated'
    RENEWED = 'renewed'
    
    CHOICES = [
        (DRAFT, 'Draft'),
        (PENDING_APPROVAL, 'Pending Approval'),
        (ACTIVE, 'Active'),
        (EXPIRED, 'Expired'),
        (TERMINATED, 'Terminated'),
        (RENEWED, 'Renewed'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'ContractStatus':
        """Create ContractStatus from string."""
        for status in cls:
            if status.value == value:
                return status
        raise ValueError(f"Invalid contract status: {value}")
    
    def is_active(self) -> bool:
        """Check if contract is currently active."""
        return self == self.ACTIVE
    
    def is_terminal(self) -> bool:
        """Check if status is terminal (no further transitions possible)."""
        return self in [self.EXPIRED, self.TERMINATED, self.RENEWED]
