"""
Notification Status Value Object
Represents the status of a notification.
"""

from enum import Enum


class NotificationStatus(Enum):
    """Notification status enumeration."""
    PENDING = 'pending'
    SENT = 'sent'
    DELIVERED = 'delivered'
    FAILED = 'failed'
    READ = 'read'
    ARCHIVED = 'archived'
    
    CHOICES = [
        (PENDING, 'Pending'),
        (SENT, 'Sent'),
        (DELIVERED, 'Delivered'),
        (FAILED, 'Failed'),
        (READ, 'Read'),
        (ARCHIVED, 'Archived'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'NotificationStatus':
        """Create NotificationStatus from string."""
        for status in cls:
            if status.value == value:
                return status
        raise ValueError(f"Invalid notification status: {value}")
    
    def is_terminal(self) -> bool:
        """Check if status is terminal (no further transitions possible)."""
        return self in [self.FAILED, self.ARCHIVED]
    
    def is_successful(self) -> bool:
        """Check if notification was successfully delivered."""
        return self in [self.SENT, self.DELIVERED, self.READ]
