"""
Maintenance History Repository Interface
Abstract repository for maintenance history.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from ..entities.maintenance_history import MaintenanceHistory


class MaintenanceHistoryRepository(ABC):
    """
    Abstract repository for maintenance history.
    Defines the contract for history data access.
    """
    
    @abstractmethod
    def save(self, history: MaintenanceHistory) -> MaintenanceHistory:
        """Save a maintenance history record."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[MaintenanceHistory]:
        """Find a maintenance history record by ID."""
        pass
    
    @abstractmethod
    def find_by_ticket_id(self, ticket_id: uuid.UUID) -> List[MaintenanceHistory]:
        """Find all history records for a maintenance ticket."""
        pass
    
    @abstractmethod
    def find_by_ticket_id_ordered(self, ticket_id: uuid.UUID) -> List[MaintenanceHistory]:
        """Find all history records for a maintenance ticket, ordered by date."""
        pass
    
    @abstractmethod
    def find_by_changed_by(self, changed_by_id: uuid.UUID) -> List[MaintenanceHistory]:
        """Find all history records changed by a user."""
        pass
    
    @abstractmethod
    def find_by_change_type(self, change_type: str) -> List[MaintenanceHistory]:
        """Find all history records with a specific change type."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[MaintenanceHistory]:
        """Find all maintenance history records."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete a maintenance history record."""
        pass
    
    @abstractmethod
    def count_by_ticket_id(self, ticket_id: uuid.UUID) -> int:
        """Count history records for a maintenance ticket."""
        pass
