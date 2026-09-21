"""
Ticket Priority Value Object
Represents the priority of a maintenance ticket.
"""

from enum import Enum


class TicketPriority(Enum):
    """Ticket priority enumeration."""
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'
    EMERGENCY = 'emergency'
    
    CHOICES = [
        (LOW, 'Low'),
        (MEDIUM, 'Medium'),
        (HIGH, 'High'),
        (CRITICAL, 'Critical'),
        (EMERGENCY, 'Emergency'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'TicketPriority':
        """Create TicketPriority from string."""
        for priority in cls:
            if priority.value == value:
                return priority
        raise ValueError(f"Invalid ticket priority: {value}")
    
    def get_numeric_value(self) -> int:
        """Get numeric value for priority comparison."""
        values = {
            self.LOW: 1,
            self.MEDIUM: 2,
            self.HIGH: 3,
            self.CRITICAL: 4,
            self.EMERGENCY: 5,
        }
        return values[self]
    
    def is_higher_than(self, other: 'TicketPriority') -> bool:
        """Check if this priority is higher than another."""
        return self.get_numeric_value() > other.get_numeric_value()
    
    def requires_immediate_attention(self) -> bool:
        """Check if priority requires immediate attention."""
        return self in [self.CRITICAL, self.EMERGENCY]
