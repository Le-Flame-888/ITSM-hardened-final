"""
User Logged In Event
Domain event raised when a user successfully logs in.
"""

import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from core.domain.events import DomainEvent


class UserLoggedIn(DomainEvent):
    """
    Event raised when a user logs in.
    """
    
    def __init__(
        self,
        aggregate_id: uuid.UUID,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        occurred_at: Optional[datetime] = None,
        correlation_id: Optional[str] = None
    ):
        super().__init__(aggregate_id, occurred_at, correlation_id)
        self._ip_address = ip_address
        self._user_agent = user_agent
    
    def event_type(self) -> str:
        """Get the event type."""
        return "user_logged_in"
    
    def _get_event_data(self) -> Dict[str, Any]:
        """Get event-specific data."""
        return {
            'ip_address': self._ip_address,
            'user_agent': self._user_agent,
        }
