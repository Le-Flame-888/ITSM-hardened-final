"""
Event Severity Value Object
Represents the severity of an event.
"""

from enum import Enum


class EventSeverity(Enum):
    """Event severity enumeration."""
    INFO = 'info'
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'
    
    CHOICES = [
        (INFO, 'Info'),
        (LOW, 'Low'),
        (MEDIUM, 'Medium'),
        (HIGH, 'High'),
        (CRITICAL, 'Critical'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'EventSeverity':
        """Create EventSeverity from string."""
        for severity in cls:
            if severity.value == value:
                return severity
        raise ValueError(f"Invalid event severity: {value}")
    
    def get_numeric_value(self) -> int:
        """Get numeric value for severity comparison."""
        values = {
            self.INFO: 1,
            self.LOW: 2,
            self.MEDIUM: 3,
            self.HIGH: 4,
            self.CRITICAL: 5,
        }
        return values[self]
    
    def requires_notification(self) -> bool:
        """Check if severity requires notification."""
        return self in [self.HIGH, self.CRITICAL]
    
    def requires_immediate_action(self) -> bool:
        """Check if severity requires immediate action."""
        return self == self.CRITICAL
