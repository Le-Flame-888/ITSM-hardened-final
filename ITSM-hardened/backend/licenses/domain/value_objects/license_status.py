"""
License Status Value Object
Represents the status of a software license.
"""

from enum import Enum


class LicenseStatus(Enum):
    """License status enumeration."""
    ACTIVE = 'active'
    EXPIRED = 'expired'
    SUSPENDED = 'suspended'
    REVOKED = 'revoked'
    PENDING = 'pending'
    
    CHOICES = [
        (ACTIVE, 'Active'),
        (EXPIRED, 'Expired'),
        (SUSPENDED, 'Suspended'),
        (REVOKED, 'Revoked'),
        (PENDING, 'Pending'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'LicenseStatus':
        """Create LicenseStatus from string."""
        for status in cls:
            if status.value == value:
                return status
        raise ValueError(f"Invalid license status: {value}")
    
    def is_usable(self) -> bool:
        """Check if license is currently usable."""
        return self == self.ACTIVE
    
    def is_terminal(self) -> bool:
        """Check if status is terminal (no further transitions possible)."""
        return self in [self.EXPIRED, self.REVOKED]
