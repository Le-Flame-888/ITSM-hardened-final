"""
Maintenance Ticket Entity
Represents a maintenance ticket for asset repair and maintenance.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException
from ..value_objects.ticket_status import TicketStatus
from ..value_objects.ticket_priority import TicketPriority


class MaintenanceTicket(AggregateRoot):
    """
    Represents a maintenance ticket for asset repair and maintenance.
    Manages the lifecycle of maintenance requests including creation,
    assignment, progress tracking, resolution, and closure.
    """
    
    class Category:
        HARDWARE = 'hardware'
        SOFTWARE = 'software'
        NETWORK = 'network'
        PERIPHERAL = 'peripheral'
        OTHER = 'other'
        
        CHOICES = [
            (HARDWARE, 'Hardware'),
            (SOFTWARE, 'Software'),
            (NETWORK, 'Network'),
            (PERIPHERAL, 'Peripheral'),
            (OTHER, 'Other'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        ticket_number: Optional[str] = None,
        asset_id: Optional[uuid.UUID] = None,
        category: str = Category.HARDWARE,
        title: str = '',
        description: str = '',
        status: str = TicketStatus.OPEN.value,
        priority: str = TicketPriority.MEDIUM.value,
        assigned_to_id: Optional[uuid.UUID] = None,
        reported_by_id: Optional[uuid.UUID] = None,
        location_id: Optional[uuid.UUID] = None,
        estimated_cost: Optional[float] = None,
        actual_cost: Optional[float] = None,
        resolution_notes: Optional[str] = None,
        opened_at: Optional[datetime] = None,
        assigned_at: Optional[datetime] = None,
        resolved_at: Optional[datetime] = None,
        closed_at: Optional[datetime] = None,
        estimated_resolution_date: Optional[datetime] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.ticket_number = ticket_number
        self.asset_id = asset_id
        self.category = category
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.assigned_to_id = assigned_to_id
        self.reported_by_id = reported_by_id
        self.location_id = location_id
        self.estimated_cost = estimated_cost
        self.actual_cost = actual_cost
        self.resolution_notes = resolution_notes
        self.opened_at = opened_at or datetime.utcnow()
        self.assigned_at = assigned_at
        self.resolved_at = resolved_at
        self.closed_at = closed_at
        self.estimated_resolution_date = estimated_resolution_date
    
    def validate(self) -> None:
        """Validate maintenance ticket data."""
        if not self.asset_id:
            raise ValidationException("Asset ID is required", field='asset_id')
        
        if not self.title or len(self.title.strip()) < 5:
            raise ValidationException("Title must be at least 5 characters", field='title')
        
        if not self.description or len(self.description.strip()) < 10:
            raise ValidationException("Description must be at least 10 characters", field='description')
        
        if self.category not in [c[0] for c in self.Category.CHOICES]:
            raise ValidationException(f"Invalid category: {self.category}", field='category')
        
        try:
            TicketStatus.from_string(self.status)
        except ValueError:
            raise ValidationException(f"Invalid status: {self.status}", field='status')
        
        try:
            TicketPriority.from_string(self.priority)
        except ValueError:
            raise ValidationException(f"Invalid priority: {self.priority}", field='priority')
        
        if self.estimated_cost is not None and self.estimated_cost < 0:
            raise ValidationException("Estimated cost cannot be negative", field='estimated_cost')
        
        if self.actual_cost is not None and self.actual_cost < 0:
            raise ValidationException("Actual cost cannot be negative", field='actual_cost')
    
    def assign(self, assigned_to_id: uuid.UUID) -> None:
        """Assign the ticket to a technician."""
        if self.status != TicketStatus.OPEN.value:
            raise ValidationException(
                f"Cannot assign ticket with status: {self.status}"
            )
        
        self.assigned_to_id = assigned_to_id
        self.status = TicketStatus.IN_PROGRESS.value
        self.assigned_at = datetime.utcnow()
        self.mark_as_updated()
    
    def start_progress(self) -> None:
        """Mark ticket as in progress."""
        if self.status != TicketStatus.OPEN.value:
            raise ValidationException(
                f"Cannot start progress on ticket with status: {self.status}"
            )
        
        self.status = TicketStatus.IN_PROGRESS.value
        self.mark_as_updated()
    
    def put_on_hold(self, reason: Optional[str] = None) -> None:
        """Put ticket on hold."""
        if self.status not in [TicketStatus.IN_PROGRESS.value, TicketStatus.OPEN.value]:
            raise ValidationException(
                f"Cannot put ticket on hold with status: {self.status}"
            )
        
        self.status = TicketStatus.ON_HOLD.value
        if reason:
            self.resolution_notes = f"{self.resolution_notes or ''}\n[On Hold: {reason}]".strip()
        self.mark_as_updated()
    
    def resume(self) -> None:
        """Resume a ticket that was on hold."""
        if self.status != TicketStatus.ON_HOLD.value:
            raise ValidationException(
                f"Cannot resume ticket with status: {self.status}"
            )
        
        self.status = TicketStatus.IN_PROGRESS.value
        self.mark_as_updated()
    
    def resolve(self, resolution_notes: str, actual_cost: Optional[float] = None) -> None:
        """Resolve the ticket."""
        if self.status not in [TicketStatus.IN_PROGRESS.value, TicketStatus.ON_HOLD.value]:
            raise ValidationException(
                f"Cannot resolve ticket with status: {self.status}"
            )
        
        self.status = TicketStatus.RESOLVED.value
        self.resolution_notes = resolution_notes
        if actual_cost is not None:
            self.actual_cost = actual_cost
        self.resolved_at = datetime.utcnow()
        self.mark_as_updated()
    
    def close(self) -> None:
        """Close the ticket."""
        if self.status != TicketStatus.RESOLVED.value:
            raise ValidationException(
                f"Cannot close ticket with status: {self.status}"
            )
        
        self.status = TicketStatus.CLOSED.value
        self.closed_at = datetime.utcnow()
        self.mark_as_updated()
    
    def cancel(self, reason: Optional[str] = None) -> None:
        """Cancel the ticket."""
        if not TicketStatus.from_string(self.status).can_be_cancelled():
            raise ValidationException(
                f"Cannot cancel ticket with status: {self.status}"
            )
        
        self.status = TicketStatus.CANCELLED.value
        if reason:
            self.resolution_notes = f"{self.resolution_notes or ''}\n[Cancelled: {reason}]".strip()
        self.closed_at = datetime.utcnow()
        self.mark_as_updated()
    
    def update_priority(self, new_priority: str) -> None:
        """Update the ticket priority."""
        try:
            TicketPriority.from_string(new_priority)
        except ValueError:
            raise ValidationException(f"Invalid priority: {new_priority}", field='priority')
        
        self.priority = new_priority
        self.mark_as_updated()
    
    def is_overdue(self) -> bool:
        """Check if ticket is overdue."""
        if not self.estimated_resolution_date:
            return False
        return datetime.utcnow() > self.estimated_resolution_date and not self.is_closed()
    
    def is_closed(self) -> bool:
        """Check if ticket is closed."""
        return self.status in [TicketStatus.CLOSED.value, TicketStatus.CANCELLED.value]
    
    def get_resolution_time_hours(self) -> Optional[float]:
        """Get resolution time in hours."""
        if not self.opened_at or not self.resolved_at:
            return None
        delta = self.resolved_at - self.opened_at
        return delta.total_seconds() / 3600
    
    def to_dict(self) -> dict:
        """Convert maintenance ticket to dictionary representation."""
        data = super().to_dict()
        data.update({
            'ticket_number': self.ticket_number,
            'asset_id': str(self.asset_id) if self.asset_id else None,
            'category': self.category,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'assigned_to_id': str(self.assigned_to_id) if self.assigned_to_id else None,
            'reported_by_id': str(self.reported_by_id) if self.reported_by_id else None,
            'location_id': str(self.location_id) if self.location_id else None,
            'estimated_cost': self.estimated_cost,
            'actual_cost': self.actual_cost,
            'resolution_notes': self.resolution_notes,
            'opened_at': self.opened_at.isoformat() if self.opened_at else None,
            'assigned_at': self.assigned_at.isoformat() if self.assigned_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'closed_at': self.closed_at.isoformat() if self.closed_at else None,
            'estimated_resolution_date': self.estimated_resolution_date.isoformat() if self.estimated_resolution_date else None,
            'is_overdue': self.is_overdue(),
            'is_closed': self.is_closed(),
            'resolution_time_hours': self.get_resolution_time_hours(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the maintenance ticket."""
        return f"MaintenanceTicket(id={self._id}, number={self.ticket_number}, status={self.status})"
