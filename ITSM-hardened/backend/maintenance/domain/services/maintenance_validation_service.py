"""
Maintenance Validation Service
Domain service for validating maintenance ticket data and business rules.
"""

from typing import List, Optional
import uuid
from datetime import datetime
from ..entities.maintenance_ticket import MaintenanceTicket
from ..repositories.maintenance_ticket_repository import MaintenanceTicketRepository
from ..value_objects.ticket_status import TicketStatus
from ..value_objects.ticket_priority import TicketPriority
from core.domain.exceptions import ValidationException


class MaintenanceValidationService:
    """
    Domain service for validating maintenance ticket data and business rules.
    Ensures maintenance tickets comply with organizational policies and constraints.
    """
    
    def __init__(self, ticket_repository: MaintenanceTicketRepository):
        self.ticket_repository = ticket_repository
    
    def validate_ticket(self, ticket: MaintenanceTicket) -> List[str]:
        """
        Validate a maintenance ticket and return list of errors.
        """
        errors = []
        
        # Basic validation
        try:
            ticket.validate()
        except ValidationException as e:
            errors.append(str(e))
        
        # Business rule validation
        business_errors = self._validate_business_rules(ticket)
        errors.extend(business_errors)
        
        return errors
    
    def _validate_business_rules(self, ticket: MaintenanceTicket) -> List[str]:
        """Validate business rules for maintenance tickets."""
        errors = []
        
        # Check if asset has too many open tickets
        asset_tickets = self.ticket_repository.find_by_asset_id(ticket.asset_id)
        open_tickets = [t for t in asset_tickets if t.status == TicketStatus.OPEN.value]
        if len(open_tickets) >= 3:  # Configurable limit
            errors.append(
                f"Asset already has {len(open_tickets)} open tickets (maximum 3)"
            )
        
        # Check cost constraints
        if ticket.estimated_cost and ticket.estimated_cost > 100000:
            errors.append("Estimated cost exceeds maximum allowed (100,000)")
        
        # Check resolution date constraints
        if ticket.estimated_resolution_date:
            if ticket.estimated_resolution_date < datetime.utcnow():
                errors.append("Estimated resolution date cannot be in the past")
            
            # Check if resolution time is reasonable
            duration_days = (ticket.estimated_resolution_date - datetime.utcnow()).days
            if duration_days > 365:  # More than 1 year
                errors.append("Estimated resolution time exceeds maximum allowed (1 year)")
            
            if duration_days < 1:
                errors.append("Estimated resolution time must be at least 1 day")
        
        # Check priority-specific rules
        priority = TicketPriority.from_string(ticket.priority)
        if priority.requires_immediate_attention():
            if not ticket.assigned_to_id:
                errors.append(
                    f"Tickets with {priority.value} priority must be assigned immediately"
                )
        
        return errors
    
    def validate_ticket_transition(
        self,
        ticket: MaintenanceTicket,
        new_status: str
    ) -> List[str]:
        """
        Validate if a ticket can transition to a new status.
        """
        errors = []
        
        current_status = TicketStatus.from_string(ticket.status)
        target_status = TicketStatus.from_string(new_status)
        
        # Define valid transitions
        valid_transitions = {
            TicketStatus.OPEN: [
                TicketStatus.IN_PROGRESS,
                TicketStatus.CANCELLED
            ],
            TicketStatus.IN_PROGRESS: [
                TicketStatus.ON_HOLD,
                TicketStatus.RESOLVED,
                TicketStatus.CANCELLED
            ],
            TicketStatus.ON_HOLD: [
                TicketStatus.IN_PROGRESS,
                TicketStatus.CANCELLED
            ],
            TicketStatus.RESOLVED: [
                TicketStatus.CLOSED
            ],
            TicketStatus.CLOSED: [],  # Terminal state
            TicketStatus.CANCELLED: [],  # Terminal state
        }
        
        if target_status not in valid_transitions.get(current_status, []):
            errors.append(
                f"Cannot transition from {current_status.value} to {target_status.value}"
            )
        
        # Additional validation for specific transitions
        if target_status == TicketStatus.IN_PROGRESS:
            if not ticket.assigned_to_id:
                errors.append("Ticket must be assigned before starting progress")
        
        if target_status == TicketStatus.RESOLVED:
            if not ticket.assigned_to_id:
                errors.append("Ticket must be assigned before resolution")
        
        return errors
    
    def validate_assignment(
        self,
        ticket: MaintenanceTicket,
        assigned_to_id: uuid.UUID
    ) -> List[str]:
        """
        Validate if a ticket can be assigned to a technician.
        """
        errors = []
        
        # Check if ticket is open
        if ticket.status != TicketStatus.OPEN.value:
            errors.append(
                f"Cannot assign ticket with status: {ticket.status}"
            )
        
        # Check if technician has too many active tickets
        technician_tickets = self.ticket_repository.find_by_assigned_to_id(assigned_to_id)
        active_tickets = [
            t for t in technician_tickets
            if t.status in [TicketStatus.IN_PROGRESS.value, TicketStatus.ON_HOLD.value]
        ]
        if len(active_tickets) >= 10:  # Configurable limit
            errors.append(
                f"Technician already has {len(active_tickets)} active tickets (maximum 10)"
            )
        
        return errors
