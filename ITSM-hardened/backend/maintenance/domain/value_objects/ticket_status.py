"""
Ticket Status Value Object
Represents the status of a maintenance ticket.
"""

from enum import Enum


class TicketStatus(Enum):
    """Ticket status enumeration."""
    OPEN = 'open'
    IN_PROGRESS = 'in_progress'
    ON_HOLD = 'on_hold'
    RESOLVED = 'resolved'
    CLOSED = 'closed'
    CANCELLED = 'cancelled'
    
    CHOICES = [
        (OPEN, 'Open'),
        (IN_PROGRESS, 'In Progress'),
        (ON_HOLD, 'On Hold'),
        (RESOLVED, 'Resolved'),
        (CLOSED, 'Closed'),
        (CANCELLED, 'Cancelled'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'TicketStatus':
        """Create TicketStatus from string."""
        for status in cls:
            if status.value == value:
                return status
        raise ValueError(f"Invalid ticket status: {value}")
    
    def is_terminal(self) -> bool:
        """Check if status is terminal (no further transitions possible)."""
        return self in [self.CLOSED, self.CANCELLED]
    
    def is_active(self) -> bool:
        """Check if status is active (ticket is being worked on)."""
        return self in [self.IN_PROGRESS, self.ON_HOLD]
    
    def can_be_cancelled(self) -> bool:
        """Check if ticket can be cancelled."""
        return self in [self.OPEN, self.IN_PROGRESS, self.ON_HOLD]
