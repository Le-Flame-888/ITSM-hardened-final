"""
User Updated Event
Domain event raised when a user is updated.
"""

import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from core.domain.events import DomainEvent


class UserUpdated(DomainEvent):
    """
    Event raised when a user is updated.
    """
    
    def __init__(
        self,
        aggregate_id: uuid.UUID,
        updated_fields: Dict[str, Any],
        updated_by: uuid.UUID,
        occurred_at: Optional[datetime] = None,
        correlation_id: Optional[str] = None
    ):
        super().__init__(aggregate_id, occurred_at, correlation_id)
        self._updated_fields = updated_fields
        self._updated_by = updated_by
    
    def event_type(self) -> str:
        """Get the event type."""
        return "user_updated"
    
    def _get_event_data(self) -> Dict[str, Any]:
        """Get event-specific data."""
        return {
            'updated_fields': self._updated_fields,
            'updated_by': str(self._updated_by),
        }
