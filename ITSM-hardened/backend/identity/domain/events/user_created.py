"""
User Created Event
Domain event raised when a new user is created.
"""

import uuid
from datetime import datetime
from typing import Dict, Any
from core.domain.events import DomainEvent


class UserCreated(DomainEvent):
    """
    Event raised when a user is created.
    """
    
    def __init__(
        self,
        aggregate_id: uuid.UUID,
        user_email: str,
        user_role: str,
        created_by: uuid.UUID,
        occurred_at: Optional[datetime] = None,
        correlation_id: Optional[str] = None
    ):
        super().__init__(aggregate_id, occurred_at, correlation_id)
        self._user_email = user_email
        self._user_role = user_role
        self._created_by = created_by
    
    def event_type(self) -> str:
        """Get the event type."""
        return "user_created"
    
    def _get_event_data(self) -> Dict[str, Any]:
        """Get event-specific data."""
        return {
            'user_email': self._user_email,
            'user_role': self._user_role,
            'created_by': str(self._created_by),
        }
