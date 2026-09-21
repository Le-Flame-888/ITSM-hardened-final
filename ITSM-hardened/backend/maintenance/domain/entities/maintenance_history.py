"""
Maintenance History Entity
Represents the history of changes to a maintenance ticket.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException


class MaintenanceHistory(Entity):
    """
    Represents a historical record of changes to a maintenance ticket.
    Tracks all state transitions and important events in the ticket lifecycle.
    """
    
    class ChangeType:
        CREATED = 'created'
        ASSIGNED = 'assigned'
        UNASSIGNED = 'unassigned'
        STARTED = 'started'
        PUT_ON_HOLD = 'put_on_hold'
        RESUMED = 'resumed'
        RESOLVED = 'resolved'
        CLOSED = 'closed'
        CANCELLED = 'cancelled'
        PRIORITY_CHANGED = 'priority_changed'
        CATEGORY_CHANGED = 'category_changed'
        NOTE_ADDED = 'note_added'
        
        CHOICES = [
            (CREATED, 'Created'),
            (ASSIGNED, 'Assigned'),
            (UNASSIGNED, 'Unassigned'),
            (STARTED, 'Started'),
            (PUT_ON_HOLD, 'Put on Hold'),
            (RESUMED, 'Resumed'),
            (RESOLVED, 'Resolved'),
            (CLOSED, 'Closed'),
            (CANCELLED, 'Cancelled'),
            (PRIORITY_CHANGED, 'Priority Changed'),
            (CATEGORY_CHANGED, 'Category Changed'),
            (NOTE_ADDED, 'Note Added'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        ticket_id: Optional[uuid.UUID] = None,
        change_type: str = ChangeType.CREATED,
        old_status: Optional[str] = None,
        new_status: Optional[str] = None,
        old_priority: Optional[str] = None,
        new_priority: Optional[str] = None,
        old_assigned_to_id: Optional[uuid.UUID] = None,
        new_assigned_to_id: Optional[uuid.UUID] = None,
        changed_by_id: Optional[uuid.UUID] = None,
        change_description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.ticket_id = ticket_id
        self.change_type = change_type
        self.old_status = old_status
        self.new_status = new_status
        self.old_priority = old_priority
        self.new_priority = new_priority
        self.old_assigned_to_id = old_assigned_to_id
        self.new_assigned_to_id = new_assigned_to_id
        self.changed_by_id = changed_by_id
        self.change_description = change_description
        self.metadata = metadata or {}
    
    def validate(self) -> None:
        """Validate maintenance history data."""
        if not self.ticket_id:
            raise ValidationException("Ticket ID is required", field='ticket_id')
        
        if self.change_type not in [c[0] for c in self.ChangeType.CHOICES]:
            raise ValidationException(f"Invalid change type: {self.change_type}", field='change_type')
    
    def to_dict(self) -> dict:
        """Convert maintenance history to dictionary representation."""
        data = super().to_dict()
        data.update({
            'ticket_id': str(self.ticket_id) if self.ticket_id else None,
            'change_type': self.change_type,
            'old_status': self.old_status,
            'new_status': self.new_status,
            'old_priority': self.old_priority,
            'new_priority': self.new_priority,
            'old_assigned_to_id': str(self.old_assigned_to_id) if self.old_assigned_to_id else None,
            'new_assigned_to_id': str(self.new_assigned_to_id) if self.new_assigned_to_id else None,
            'changed_by_id': str(self.changed_by_id) if self.changed_by_id else None,
            'change_description': self.change_description,
            'metadata': self.metadata,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the maintenance history."""
        return f"MaintenanceHistory(id={self._id}, ticket_id={self.ticket_id}, change_type={self.change_type})"
