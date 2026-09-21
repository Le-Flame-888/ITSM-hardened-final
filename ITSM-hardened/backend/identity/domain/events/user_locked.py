"""
User Locked Event
Domain event raised when a user account is locked.
"""

import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from core.domain.events import DomainEvent


class UserLocked(DomainEvent):
    """
    Event raised when a user account is locked.
    """
    
    def __init__(
        self,
        aggregate_id: uuid.UUID,
        reason: str = "Too many failed login attempts",
        occurred_at: Optional[datetime] = None,
        correlation_id: Optional[str] = None
    ):
        super().__init__(aggregate_id, occurred_at, correlation_id)
        self._reason = reason
    
    def event_type(self) -> str:
        """Get the event type."""
        return "user_locked"
    
    def _get_event_data(self) -> Dict[str, Any]:
        """Get event-specific data."""
        return {
            'reason': self._reason,
        }
