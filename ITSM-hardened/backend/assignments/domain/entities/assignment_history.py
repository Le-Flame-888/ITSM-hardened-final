"""
Assignment History Entity
Represents the history of changes to an assignment.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException


class AssignmentHistory(Entity):
    """
    Represents a historical record of changes to an assignment.
    Tracks all state transitions and important events in the assignment lifecycle.
    """
    
    class ChangeType:
        CREATED = 'created'
        ACTIVATED = 'activated'
        SUSPENDED = 'suspended'
        RESUMED = 'resumed'
        RETURNED = 'returned'
        TRANSFERRED = 'transferred'
        CANCELLED = 'cancelled'
        UPDATED = 'updated'
        
        CHOICES = [
            (CREATED, 'Created'),
            (ACTIVATED, 'Activated'),
            (SUSPENDED, 'Suspended'),
            (RESUMED, 'Resumed'),
            (RETURNED, 'Returned'),
            (TRANSFERRED, 'Transferred'),
            (CANCELLED, 'Cancelled'),
            (UPDATED, 'Updated'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        assignment_id: Optional[uuid.UUID] = None,
        change_type: str = ChangeType.CREATED,
        old_status: Optional[str] = None,
        new_status: Optional[str] = None,
        old_assigned_to_id: Optional[uuid.UUID] = None,
        new_assigned_to_id: Optional[uuid.UUID] = None,
        changed_by_id: Optional[uuid.UUID] = None,
        change_reason: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.assignment_id = assignment_id
        self.change_type = change_type
        self.old_status = old_status
        self.new_status = new_status
        self.old_assigned_to_id = old_assigned_to_id
        self.new_assigned_to_id = new_assigned_to_id
        self.changed_by_id = changed_by_id
        self.change_reason = change_reason
        self.metadata = metadata or {}
    
    def validate(self) -> None:
        """Validate assignment history data."""
        if not self.assignment_id:
            raise ValidationException("Assignment ID is required", field='assignment_id')
        
        if self.change_type not in [c[0] for c in self.ChangeType.CHOICES]:
            raise ValidationException(f"Invalid change type: {self.change_type}", field='change_type')
    
    def to_dict(self) -> dict:
        """Convert assignment history to dictionary representation."""
        data = super().to_dict()
        data.update({
            'assignment_id': str(self.assignment_id) if self.assignment_id else None,
            'change_type': self.change_type,
            'old_status': self.old_status,
            'new_status': self.new_status,
            'old_assigned_to_id': str(self.old_assigned_to_id) if self.old_assigned_to_id else None,
            'new_assigned_to_id': str(self.new_assigned_to_id) if self.new_assigned_to_id else None,
            'changed_by_id': str(self.changed_by_id) if self.changed_by_id else None,
            'change_reason': self.change_reason,
            'metadata': self.metadata,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the assignment history."""
        return f"AssignmentHistory(id={self._id}, assignment_id={self.assignment_id}, change_type={self.change_type})"
