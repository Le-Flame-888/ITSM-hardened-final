"""
Asset Timeline Entity
Represents the timeline of events for an asset.
"""

import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException


class AssetTimeline(AggregateRoot):
    """
    Represents the timeline of events for an asset.
    Aggregates all events related to an asset to provide
    a complete historical view of the asset lifecycle.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        asset_id: Optional[uuid.UUID] = None,
        event_ids: Optional[List[uuid.UUID]] = None,
        summary: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.asset_id = asset_id
        self.event_ids = event_ids or []
        self.summary = summary
        self.metadata = metadata or {}
    
    def validate(self) -> None:
        """Validate asset timeline data."""
        if not self.asset_id:
            raise ValidationException("Asset ID is required", field='asset_id')
    
    def add_event(self, event_id: uuid.UUID) -> None:
        """Add an event to the timeline."""
        if event_id not in self.event_ids:
            self.event_ids.append(event_id)
            self.mark_as_updated()
    
    def remove_event(self, event_id: uuid.UUID) -> None:
        """Remove an event from the timeline."""
        if event_id in self.event_ids:
            self.event_ids.remove(event_id)
            self.mark_as_updated()
    
    def get_event_count(self) -> int:
        """Get the total number of events in the timeline."""
        return len(self.event_ids)
    
    def update_summary(self, summary: str) -> None:
        """Update the timeline summary."""
        self.summary = summary
        self.mark_as_updated()
    
    def to_dict(self) -> dict:
        """Convert asset timeline to dictionary representation."""
        data = super().to_dict()
        data.update({
            'asset_id': str(self.asset_id) if self.asset_id else None,
            'event_ids': [str(eid) for eid in self.event_ids],
            'event_count': self.get_event_count(),
            'summary': self.summary,
            'metadata': self.metadata,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the asset timeline."""
        return f"AssetTimeline(id={self._id}, asset_id={self.asset_id}, events={len(self.event_ids)})"
