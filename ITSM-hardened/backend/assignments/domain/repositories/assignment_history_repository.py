"""
Assignment History Repository Interface
Abstract repository for assignment history.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from ..entities.assignment_history import AssignmentHistory


class AssignmentHistoryRepository(ABC):
    """
    Abstract repository for assignment history.
    Defines the contract for history data access.
    """
    
    @abstractmethod
    def save(self, history: AssignmentHistory) -> AssignmentHistory:
        """Save an assignment history record."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[AssignmentHistory]:
        """Find an assignment history record by ID."""
        pass
    
    @abstractmethod
    def find_by_assignment_id(self, assignment_id: uuid.UUID) -> List[AssignmentHistory]:
        """Find all history records for an assignment."""
        pass
    
    @abstractmethod
    def find_by_assignment_id_ordered(self, assignment_id: uuid.UUID) -> List[AssignmentHistory]:
        """Find all history records for an assignment, ordered by date."""
        pass
    
    @abstractmethod
    def find_by_changed_by(self, changed_by_id: uuid.UUID) -> List[AssignmentHistory]:
        """Find all history records changed by a user."""
        pass
    
    @abstractmethod
    def find_by_change_type(self, change_type: str) -> List[AssignmentHistory]:
        """Find all history records with a specific change type."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[AssignmentHistory]:
        """Find all assignment history records."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete an assignment history record."""
        pass
    
    @abstractmethod
    def count_by_assignment_id(self, assignment_id: uuid.UUID) -> int:
        """Count history records for an assignment."""
        pass
