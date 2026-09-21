"""
Maintenance Service
Domain service for maintenance ticket and repair workflow management.
"""

from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from ..entities.maintenance_ticket import MaintenanceTicket
from ..entities.maintenance_history import MaintenanceHistory
from ..repositories.maintenance_ticket_repository import MaintenanceTicketRepository
from ..repositories.maintenance_history_repository import MaintenanceHistoryRepository
from ..value_objects.ticket_status import TicketStatus
from ..value_objects.ticket_priority import TicketPriority
from core.domain.exceptions import ValidationException


class MaintenanceService:
    """
    Domain service for maintenance ticket and repair workflow management.
    Handles business logic for creating, assigning, progressing, resolving,
    and closing maintenance tickets.
    """
    
    def __init__(
        self,
        ticket_repository: MaintenanceTicketRepository,
        history_repository: MaintenanceHistoryRepository
    ):
        self.ticket_repository = ticket_repository
        self.history_repository = history_repository
    
    def create_ticket(
        self,
        asset_id: uuid.UUID,
        title: str,
        description: str,
        category: str = MaintenanceTicket.Category.HARDWARE,
        priority: str = TicketPriority.MEDIUM.value,
        reported_by_id: Optional[uuid.UUID] = None,
        location_id: Optional[uuid.UUID] = None,
        estimated_cost: Optional[float] = None,
        estimated_resolution_date: Optional[datetime] = None
    ) -> MaintenanceTicket:
        """
        Create a new maintenance ticket.
        """
        ticket = MaintenanceTicket(
            asset_id=asset_id,
            category=category,
            title=title,
            description=description,
            status=TicketStatus.OPEN.value,
            priority=priority,
            reported_by_id=reported_by_id,
            location_id=location_id,
            estimated_cost=estimated_cost,
            estimated_resolution_date=estimated_resolution_date
        )
        ticket.validate()
        
        saved_ticket = self.ticket_repository.save(ticket)
        
        # Record history
        self._record_history(
            ticket_id=saved_ticket.id,
            change_type=MaintenanceHistory.ChangeType.CREATED,
            new_status=saved_ticket.status,
            new_priority=saved_ticket.priority,
            changed_by_id=reported_by_id
        )
        
        return saved_ticket
    
    def assign_ticket(
        self,
        ticket_id: uuid.UUID,
        assigned_to_id: uuid.UUID,
        assigned_by_id: Optional[uuid.UUID] = None
    ) -> MaintenanceTicket:
        """
        Assign a maintenance ticket to a technician.
        """
        ticket = self.ticket_repository.find_by_id(ticket_id)
        if not ticket:
            raise ValidationException(f"Maintenance ticket not found: {ticket_id}")
        
        old_assigned_to_id = ticket.assigned_to_id
        old_status = ticket.status
        ticket.assign(assigned_to_id)
        
        saved_ticket = self.ticket_repository.save(ticket)
        
        # Record history
        self._record_history(
            ticket_id=ticket_id,
            change_type=MaintenanceHistory.ChangeType.ASSIGNED,
            old_status=old_status,
            new_status=ticket.status,
            old_assigned_to_id=old_assigned_to_id,
            new_assigned_to_id=assigned_to_id,
            changed_by_id=assigned_by_id
        )
        
        return saved_ticket
    
    def start_ticket(
        self,
        ticket_id: uuid.UUID,
        started_by_id: Optional[uuid.UUID] = None
    ) -> MaintenanceTicket:
        """
        Start progress on a maintenance ticket.
        """
        ticket = self.ticket_repository.find_by_id(ticket_id)
        if not ticket:
            raise ValidationException(f"Maintenance ticket not found: {ticket_id}")
        
        old_status = ticket.status
        ticket.start_progress()
        
        saved_ticket = self.ticket_repository.save(ticket)
        
        # Record history
        self._record_history(
            ticket_id=ticket_id,
            change_type=MaintenanceHistory.ChangeType.STARTED,
            old_status=old_status,
            new_status=ticket.status,
            changed_by_id=started_by_id
        )
        
        return saved_ticket
    
    def put_on_hold(
        self,
        ticket_id: uuid.UUID,
        reason: Optional[str] = None,
        put_on_hold_by_id: Optional[uuid.UUID] = None
    ) -> MaintenanceTicket:
        """
        Put a maintenance ticket on hold.
        """
        ticket = self.ticket_repository.find_by_id(ticket_id)
        if not ticket:
            raise ValidationException(f"Maintenance ticket not found: {ticket_id}")
        
        old_status = ticket.status
        ticket.put_on_hold(reason)
        
        saved_ticket = self.ticket_repository.save(ticket)
        
        # Record history
        self._record_history(
            ticket_id=ticket_id,
            change_type=MaintenanceHistory.ChangeType.PUT_ON_HOLD,
            old_status=old_status,
            new_status=ticket.status,
            changed_by_id=put_on_hold_by_id,
            change_description=reason
        )
        
        return saved_ticket
    
    def resume_ticket(
        self,
        ticket_id: uuid.UUID,
        resumed_by_id: Optional[uuid.UUID] = None
    ) -> MaintenanceTicket:
        """
        Resume a maintenance ticket that was on hold.
        """
        ticket = self.ticket_repository.find_by_id(ticket_id)
        if not ticket:
            raise ValidationException(f"Maintenance ticket not found: {ticket_id}")
        
        old_status = ticket.status
        ticket.resume()
        
        saved_ticket = self.ticket_repository.save(ticket)
        
        # Record history
        self._record_history(
            ticket_id=ticket_id,
            change_type=MaintenanceHistory.ChangeType.RESUMED,
            old_status=old_status,
            new_status=ticket.status,
            changed_by_id=resumed_by_id
        )
        
        return saved_ticket
    
    def resolve_ticket(
        self,
        ticket_id: uuid.UUID,
        resolution_notes: str,
        actual_cost: Optional[float] = None,
        resolved_by_id: Optional[uuid.UUID] = None
    ) -> MaintenanceTicket:
        """
        Resolve a maintenance ticket.
        """
        ticket = self.ticket_repository.find_by_id(ticket_id)
        if not ticket:
            raise ValidationException(f"Maintenance ticket not found: {ticket_id}")
        
        old_status = ticket.status
        ticket.resolve(resolution_notes, actual_cost)
        
        saved_ticket = self.ticket_repository.save(ticket)
        
        # Record history
        self._record_history(
            ticket_id=ticket_id,
            change_type=MaintenanceHistory.ChangeType.RESOLVED,
            old_status=old_status,
            new_status=ticket.status,
            changed_by_id=resolved_by_id,
            change_description=resolution_notes
        )
        
        return saved_ticket
    
    def close_ticket(
        self,
        ticket_id: uuid.UUID,
        closed_by_id: Optional[uuid.UUID] = None
    ) -> MaintenanceTicket:
        """
        Close a maintenance ticket.
        """
        ticket = self.ticket_repository.find_by_id(ticket_id)
        if not ticket:
            raise ValidationException(f"Maintenance ticket not found: {ticket_id}")
        
        old_status = ticket.status
        ticket.close()
        
        saved_ticket = self.ticket_repository.save(ticket)
        
        # Record history
        self._record_history(
            ticket_id=ticket_id,
            change_type=MaintenanceHistory.ChangeType.CLOSED,
            old_status=old_status,
            new_status=ticket.status,
            changed_by_id=closed_by_id
        )
        
        return saved_ticket
    
    def cancel_ticket(
        self,
        ticket_id: uuid.UUID,
        reason: Optional[str] = None,
        cancelled_by_id: Optional[uuid.UUID] = None
    ) -> MaintenanceTicket:
        """
        Cancel a maintenance ticket.
        """
        ticket = self.ticket_repository.find_by_id(ticket_id)
        if not ticket:
            raise ValidationException(f"Maintenance ticket not found: {ticket_id}")
        
        old_status = ticket.status
        ticket.cancel(reason)
        
        saved_ticket = self.ticket_repository.save(ticket)
        
        # Record history
        self._record_history(
            ticket_id=ticket_id,
            change_type=MaintenanceHistory.ChangeType.CANCELLED,
            old_status=old_status,
            new_status=ticket.status,
            changed_by_id=cancelled_by_id,
            change_description=reason
        )
        
        return saved_ticket
    
    def update_priority(
        self,
        ticket_id: uuid.UUID,
        new_priority: str,
        updated_by_id: Optional[uuid.UUID] = None
    ) -> MaintenanceTicket:
        """
        Update the priority of a maintenance ticket.
        """
        ticket = self.ticket_repository.find_by_id(ticket_id)
        if not ticket:
            raise ValidationException(f"Maintenance ticket not found: {ticket_id}")
        
        old_priority = ticket.priority
        ticket.update_priority(new_priority)
        
        saved_ticket = self.ticket_repository.save(ticket)
        
        # Record history
        self._record_history(
            ticket_id=ticket_id,
            change_type=MaintenanceHistory.ChangeType.PRIORITY_CHANGED,
            old_priority=old_priority,
            new_priority=new_priority,
            changed_by_id=updated_by_id
        )
        
        return saved_ticket
    
    def get_ticket_history(self, ticket_id: uuid.UUID) -> List[MaintenanceHistory]:
        """
        Get the complete history of a maintenance ticket.
        """
        return self.history_repository.find_by_ticket_id_ordered(ticket_id)
    
    def get_technician_tickets(self, technician_id: uuid.UUID) -> List[MaintenanceTicket]:
        """
        Get all maintenance tickets assigned to a technician.
        """
        return self.ticket_repository.find_by_assigned_to_id(technician_id)
    
    def get_asset_tickets(self, asset_id: uuid.UUID) -> List[MaintenanceTicket]:
        """
        Get all maintenance tickets for an asset.
        """
        return self.ticket_repository.find_by_asset_id(asset_id)
    
    def get_open_tickets(self) -> List[MaintenanceTicket]:
        """
        Get all open maintenance tickets.
        """
        return self.ticket_repository.find_open_tickets()
    
    def get_overdue_tickets(self) -> List[MaintenanceTicket]:
        """
        Get all overdue maintenance tickets.
        """
        return self.ticket_repository.find_overdue_tickets()
    
    def get_high_priority_tickets(self) -> List[MaintenanceTicket]:
        """
        Get all high priority maintenance tickets.
        """
        return self.ticket_repository.find_high_priority_tickets()
    
    def get_maintenance_statistics(self) -> Dict[str, Any]:
        """
        Get maintenance statistics.
        """
        total = self.ticket_repository.count()
        open_count = self.ticket_repository.count_by_status(TicketStatus.OPEN.value)
        in_progress = self.ticket_repository.count_by_status(TicketStatus.IN_PROGRESS.value)
        on_hold = self.ticket_repository.count_by_status(TicketStatus.ON_HOLD.value)
        resolved = self.ticket_repository.count_by_status(TicketStatus.RESOLVED.value)
        closed = self.ticket_repository.count_by_status(TicketStatus.CLOSED.value)
        cancelled = self.ticket_repository.count_by_status(TicketStatus.CANCELLED.value)
        
        low = self.ticket_repository.count_by_priority(TicketPriority.LOW.value)
        medium = self.ticket_repository.count_by_priority(TicketPriority.MEDIUM.value)
        high = self.ticket_repository.count_by_priority(TicketPriority.HIGH.value)
        critical = self.ticket_repository.count_by_priority(TicketPriority.CRITICAL.value)
        emergency = self.ticket_repository.count_by_priority(TicketPriority.EMERGENCY.value)
        
        overdue = len(self.get_overdue_tickets())
        
        return {
            'total': total,
            'by_status': {
                'open': open_count,
                'in_progress': in_progress,
                'on_hold': on_hold,
                'resolved': resolved,
                'closed': closed,
                'cancelled': cancelled,
            },
            'by_priority': {
                'low': low,
                'medium': medium,
                'high': high,
                'critical': critical,
                'emergency': emergency,
            },
            'overdue': overdue,
            'resolution_rate': ((closed + cancelled) / total * 100) if total > 0 else 0
        }
    
    def _record_history(
        self,
        ticket_id: uuid.UUID,
        change_type: str,
        old_status: Optional[str] = None,
        new_status: Optional[str] = None,
        old_priority: Optional[str] = None,
        new_priority: Optional[str] = None,
        old_assigned_to_id: Optional[uuid.UUID] = None,
        new_assigned_to_id: Optional[uuid.UUID] = None,
        changed_by_id: Optional[uuid.UUID] = None,
        change_description: Optional[str] = None
    ) -> MaintenanceHistory:
        """Record a maintenance history entry."""
        history = MaintenanceHistory(
            ticket_id=ticket_id,
            change_type=change_type,
            old_status=old_status,
            new_status=new_status,
            old_priority=old_priority,
            new_priority=new_priority,
            old_assigned_to_id=old_assigned_to_id,
            new_assigned_to_id=new_assigned_to_id,
            changed_by_id=changed_by_id,
            change_description=change_description
        )
        history.validate()
        return self.history_repository.save(history)
