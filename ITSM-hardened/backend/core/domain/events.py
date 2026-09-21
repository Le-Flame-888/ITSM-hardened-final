"""
Domain Event Classes
Provides base classes for domain events following event-driven architecture.
"""

import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Optional


class DomainEvent(ABC):
    """
    Abstract base class for domain events.
    Domain events represent something that happened in the domain that domain experts care about.
    """
    
    def __init__(
        self,
        aggregate_id: uuid.UUID,
        occurred_at: Optional[datetime] = None,
        correlation_id: Optional[str] = None
    ):
        self._id = uuid.uuid4()
        self._aggregate_id = aggregate_id
        self._occurred_at = occurred_at or datetime.utcnow()
        self._correlation_id = correlation_id
    
    @property
    def id(self) -> uuid.UUID:
        """Get the event's unique identifier."""
        return self._id
    
    @property
    def aggregate_id(self) -> uuid.UUID:
        """Get the ID of the aggregate that generated this event."""
        return self._aggregate_id
    
    @property
    def occurred_at(self) -> datetime:
        """Get when the event occurred."""
        return self._occurred_at
    
    @property
    def correlation_id(self) -> Optional[str]:
        """Get the correlation ID for linking related events."""
        return self._correlation_id
    
    @abstractmethod
    def event_type(self) -> str:
        """Get the event type name."""
        pass
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary representation."""
        return {
            'id': str(self._id),
            'event_type': self.event_type(),
            'aggregate_id': str(self._aggregate_id),
            'occurred_at': self._occurred_at.isoformat(),
            'correlation_id': self._correlation_id,
            'data': self._get_event_data(),
        }
    
    @abstractmethod
    def _get_event_data(self) -> Dict[str, Any]:
        """Get event-specific data."""
        pass
    
    def __repr__(self) -> str:
        """String representation of the event."""
        return f"{self.event_type()}(aggregate_id={self._aggregate_id}, occurred_at={self._occurred_at})"


class EventHandler(ABC):
    """
    Abstract base class for event handlers.
    Event handlers respond to domain events.
    """
    
    @abstractmethod
    def handle(self, event: DomainEvent) -> None:
        """Handle the domain event."""
        pass
    
    @abstractmethod
    def can_handle(self, event_type: str) -> bool:
        """Check if this handler can handle the given event type."""
        pass
