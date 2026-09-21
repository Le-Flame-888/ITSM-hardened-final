"""
Maintenance Ticket Repository Interface
Abstract repository for maintenance tickets.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from datetime import datetime
from ..entities.maintenance_ticket import MaintenanceTicket


class MaintenanceTicketRepository(ABC):
    """
    Abstract repository for maintenance tickets.
    Defines the contract for ticket data access.
    """
    
    @abstractmethod
    def save(self, ticket: MaintenanceTicket) -> MaintenanceTicket:
        """Save a maintenance ticket."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[MaintenanceTicket]:
        """Find a maintenance ticket by ID."""
        pass
    
    @abstractmethod
    def find_by_ticket_number(self, ticket_number: str) -> Optional[MaintenanceTicket]:
        """Find a maintenance ticket by ticket number."""
        pass
    
    @abstractmethod
    def find_by_asset_id(self, asset_id: uuid.UUID) -> List[MaintenanceTicket]:
        """Find all maintenance tickets for an asset."""
        pass
    
    @abstractmethod
    def find_by_assigned_to_id(self, assigned_to_id: uuid.UUID) -> List[MaintenanceTicket]:
        """Find all maintenance tickets assigned to a technician."""
        pass
    
    @abstractmethod
    def find_by_reported_by_id(self, reported_by_id: uuid.UUID) -> List[MaintenanceTicket]:
        """Find all maintenance tickets reported by a user."""
        pass
    
    @abstractmethod
    def find_by_status(self, status: str) -> List[MaintenanceTicket]:
        """Find all maintenance tickets with a specific status."""
        pass
    
    @abstractmethod
    def find_by_priority(self, priority: str) -> List[MaintenanceTicket]:
        """Find all maintenance tickets with a specific priority."""
        pass
    
    @abstractmethod
    def find_by_category(self, category: str) -> List[MaintenanceTicket]:
        """Find all maintenance tickets with a specific category."""
        pass
    
    @abstractmethod
    def find_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[MaintenanceTicket]:
        """Find maintenance tickets within a date range."""
        pass
    
    @abstractmethod
    def find_open_tickets(self) -> List[MaintenanceTicket]:
        """Find all open maintenance tickets."""
        pass
    
    @abstractmethod
    def find_overdue_tickets(self) -> List[MaintenanceTicket]:
        """Find all overdue maintenance tickets."""
        pass
    
    @abstractmethod
    def find_high_priority_tickets(self) -> List[MaintenanceTicket]:
        """Find all high priority maintenance tickets."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[MaintenanceTicket]:
        """Find all maintenance tickets."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete a maintenance ticket."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total maintenance tickets."""
        pass
    
    @abstractmethod
    def count_by_status(self, status: str) -> int:
        """Count maintenance tickets by status."""
        pass
    
    @abstractmethod
    def count_by_priority(self, priority: str) -> int:
        """Count maintenance tickets by priority."""
        pass
