"""
Asset Event Entity
Represents a business event in the asset lifecycle.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import Entity
from core.domain.events import DomainEvent
from core.domain.exceptions import ValidationException
from ..value_objects.event_type import EventType
from ..value_objects.event_severity import EventSeverity


class AssetEvent(Entity):
    """
    Represents a business event in the asset lifecycle.
    Captures important state changes and actions for audit trail
    and event-driven architecture.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        asset_id: Optional[uuid.UUID] = None,
        event_type: str = EventType.CREATED.value,
        severity: str = EventSeverity.INFO.value,
        title: str = '',
        description: Optional[str] = None,
        event_data: Optional[Dict[str, Any]] = None,
        user_id: Optional[uuid.UUID] = None,
        correlation_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.asset_id = asset_id
        self.event_type = event_type
        self.severity = severity
        self.title = title
        self.description = description
        self.event_data = event_data or {}
        self.user_id = user_id
        self.correlation_id = correlation_id
        self.metadata = metadata or {}
    
    def validate(self) -> None:
        """Validate asset event data."""
        if not self.asset_id:
            raise ValidationException("Asset ID is required", field='asset_id')
        
        if not self.title or len(self.title.strip()) < 3:
            raise ValidationException("Title must be at least 3 characters", field='title')
        
        try:
            EventType.from_string(self.event_type)
        except ValueError:
            raise ValidationException(f"Invalid event type: {self.event_type}", field='event_type')
        
        try:
            EventSeverity.from_string(self.severity)
        except ValueError:
            raise ValidationException(f"Invalid severity: {self.severity}", field='severity')
    
    def to_dict(self) -> dict:
        """Convert asset event to dictionary representation."""
        data = super().to_dict()
        data.update({
            'asset_id': str(self.asset_id) if self.asset_id else None,
            'event_type': self.event_type,
            'severity': self.severity,
            'title': self.title,
            'description': self.description,
            'event_data': self.event_data,
            'user_id': str(self.user_id) if self.user_id else None,
            'correlation_id': self.correlation_id,
            'metadata': self.metadata,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the asset event."""
        return f"AssetEvent(id={self._id}, asset_id={self.asset_id}, type={self.event_type})"
