"""
Notification Priority Value Object
Represents the priority of a notification.
"""

from enum import Enum


class NotificationPriority(Enum):
    """Notification priority enumeration."""
    LOW = 'low'
    NORMAL = 'normal'
    HIGH = 'high'
    URGENT = 'urgent'
    CRITICAL = 'critical'
    
    CHOICES = [
        (LOW, 'Low'),
        (NORMAL, 'Normal'),
        (HIGH, 'High'),
        (URGENT, 'Urgent'),
        (CRITICAL, 'Critical'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'NotificationPriority':
        """Create NotificationPriority from string."""
        for priority in cls:
            if priority.value == value:
                return priority
        raise ValueError(f"Invalid notification priority: {value}")
    
    def get_numeric_value(self) -> int:
        """Get numeric value for priority comparison."""
        values = {
            self.LOW: 1,
            self.NORMAL: 2,
            self.HIGH: 3,
            self.URGENT: 4,
            self.CRITICAL: 5,
        }
        return values[self]
    
    def requires_immediate_delivery(self) -> bool:
        """Check if priority requires immediate delivery."""
        return self in [self.URGENT, self.CRITICAL]
