"""
Assignment Entity
Represents an asset assignment to a user or organizational unit.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException
from ..value_objects.assignment_status import AssignmentStatus
from ..value_objects.assignment_type import AssignmentType


class Assignment(AggregateRoot):
    """
    Represents an asset assignment to a user or organizational unit.
    Manages the lifecycle of asset assignments including creation, activation,
    suspension, return, transfer, and cancellation.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        asset_id: Optional[uuid.UUID] = None,
        assigned_to_id: Optional[uuid.UUID] = None,
        assigned_to_type: str = 'user',  # 'user' or 'organization'
        assignment_type: str = AssignmentType.PERMANENT.value,
        status: str = AssignmentStatus.PENDING.value,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        location_id: Optional[uuid.UUID] = None,
        purpose: Optional[str] = None,
        notes: Optional[str] = None,
        assigned_by_id: Optional[uuid.UUID] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.asset_id = asset_id
        self.assigned_to_id = assigned_to_id
        self.assigned_to_type = assigned_to_type
        self.assignment_type = assignment_type
        self.status = status
        self.start_date = start_date
        self.end_date = end_date
        self.location_id = location_id
        self.purpose = purpose
        self.notes = notes
        self.assigned_by_id = assigned_by_id
    
    def validate(self) -> None:
        """Validate assignment data."""
        if not self.asset_id:
            raise ValidationException("Asset ID is required", field='asset_id')
        
        if not self.assigned_to_id:
            raise ValidationException("Assigned to ID is required", field='assigned_to_id')
        
        if self.assigned_to_type not in ['user', 'organization']:
            raise ValidationException(
                f"Invalid assigned_to_type: {self.assigned_to_type}",
                field='assigned_to_type'
            )
        
        try:
            AssignmentType.from_string(self.assignment_type)
        except ValueError:
            raise ValidationException(f"Invalid assignment type: {self.assignment_type}", field='assignment_type')
        
        try:
            AssignmentStatus.from_string(self.status)
        except ValueError:
            raise ValidationException(f"Invalid status: {self.status}", field='status')
        
        # Validate dates
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationException("End date must be after start date", field='end_date')
        
        # Check if assignment type requires end date
        assignment_type = AssignmentType.from_string(self.assignment_type)
        if assignment_type.requires_end_date() and not self.end_date:
            raise ValidationException(
                f"Assignment type {assignment_type.value} requires an end date",
                field='end_date'
            )
    
    def activate(self) -> None:
        """Activate the assignment."""
        if self.status != AssignmentStatus.PENDING.value:
            raise ValidationException(
                f"Cannot activate assignment with status: {self.status}"
            )
        
        self.status = AssignmentStatus.ACTIVE.value
        if not self.start_date:
            self.start_date = datetime.utcnow()
        self.mark_as_updated()
    
    def suspend(self, reason: Optional[str] = None) -> None:
        """Suspend the assignment."""
        if self.status != AssignmentStatus.ACTIVE.value:
            raise ValidationException(
                f"Cannot suspend assignment with status: {self.status}"
            )
        
        self.status = AssignmentStatus.SUSPENDED.value
        if reason:
            self.notes = f"{self.notes or ''}\n[Suspended: {reason}]".strip()
        self.mark_as_updated()
    
    def resume(self) -> None:
        """Resume a suspended assignment."""
        if self.status != AssignmentStatus.SUSPENDED.value:
            raise ValidationException(
                f"Cannot resume assignment with status: {self.status}"
            )
        
        self.status = AssignmentStatus.ACTIVE.value
        self.mark_as_updated()
    
    def return_asset(self, condition: Optional[str] = None) -> None:
        """Return the asset."""
        if not AssignmentStatus.from_string(self.status).can_be_returned():
            raise ValidationException(
                f"Cannot return assignment with status: {self.status}"
            )
        
        self.status = AssignmentStatus.RETURNED.value
        if condition:
            self.notes = f"{self.notes or ''}\n[Return condition: {condition}]".strip()
        self.mark_as_updated()
    
    def transfer(self, new_assigned_to_id: uuid.UUID, reason: Optional[str] = None) -> None:
        """Transfer the assignment to another user/organization."""
        if self.status != AssignmentStatus.ACTIVE.value:
            raise ValidationException(
                f"Cannot transfer assignment with status: {self.status}"
            )
        
        self.status = AssignmentStatus.TRANSFERRED.value
        self.assigned_to_id = new_assigned_to_id
        if reason:
            self.notes = f"{self.notes or ''}\n[Transferred: {reason}]".strip()
        self.mark_as_updated()
    
    def cancel(self, reason: Optional[str] = None) -> None:
        """Cancel the assignment."""
        if not AssignmentStatus.from_string(self.status).can_be_cancelled():
            raise ValidationException(
                f"Cannot cancel assignment with status: {self.status}"
            )
        
        self.status = AssignmentStatus.CANCELLED.value
        if reason:
            self.notes = f"{self.notes or ''}\n[Cancelled: {reason}]".strip()
        self.mark_as_updated()
    
    def is_active(self) -> bool:
        """Check if assignment is currently active."""
        return self.status == AssignmentStatus.ACTIVE.value
    
    def is_expired(self) -> bool:
        """Check if assignment has expired."""
        if not self.end_date:
            return False
        return datetime.utcnow() > self.end_date
    
    def get_duration_days(self) -> Optional[int]:
        """Get assignment duration in days."""
        if not self.start_date or not self.end_date:
            return None
        return (self.end_date - self.start_date).days
    
    def to_dict(self) -> dict:
        """Convert assignment to dictionary representation."""
        data = super().to_dict()
        data.update({
            'asset_id': str(self.asset_id) if self.asset_id else None,
            'assigned_to_id': str(self.assigned_to_id) if self.assigned_to_id else None,
            'assigned_to_type': self.assigned_to_type,
            'assignment_type': self.assignment_type,
            'status': self.status,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'location_id': str(self.location_id) if self.location_id else None,
            'purpose': self.purpose,
            'notes': self.notes,
            'assigned_by_id': str(self.assigned_by_id) if self.assigned_by_id else None,
            'is_active': self.is_active(),
            'is_expired': self.is_expired(),
            'duration_days': self.get_duration_days(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the assignment."""
        return f"Assignment(id={self._id}, asset_id={self.asset_id}, status={self.status})"
