"""
Assignment Repository Interface
Abstract repository for asset assignments.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from datetime import datetime
from ..entities.assignment import Assignment


class AssignmentRepository(ABC):
    """
    Abstract repository for asset assignments.
    Defines the contract for assignment data access.
    """
    
    @abstractmethod
    def save(self, assignment: Assignment) -> Assignment:
        """Save an assignment."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[Assignment]:
        """Find an assignment by ID."""
        pass
    
    @abstractmethod
    def find_by_asset_id(self, asset_id: uuid.UUID) -> List[Assignment]:
        """Find all assignments for an asset."""
        pass
    
    @abstractmethod
    def find_active_by_asset_id(self, asset_id: uuid.UUID) -> Optional[Assignment]:
        """Find the active assignment for an asset."""
        pass
    
    @abstractmethod
    def find_by_assigned_to_id(self, assigned_to_id: uuid.UUID) -> List[Assignment]:
        """Find all assignments for a user/organization."""
        pass
    
    @abstractmethod
    def find_active_by_assigned_to_id(self, assigned_to_id: uuid.UUID) -> List[Assignment]:
        """Find all active assignments for a user/organization."""
        pass
    
    @abstractmethod
    def find_by_status(self, status: str) -> List[Assignment]:
        """Find all assignments with a specific status."""
        pass
    
    @abstractmethod
    def find_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[Assignment]:
        """Find assignments within a date range."""
        pass
    
    @abstractmethod
    def find_expired_assignments(self) -> List[Assignment]:
        """Find all expired assignments."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Assignment]:
        """Find all assignments."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete an assignment."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total assignments."""
        pass
    
    @abstractmethod
    def count_by_status(self, status: str) -> int:
        """Count assignments by status."""
        pass
    
    @abstractmethod
    def count_by_asset_id(self, asset_id: uuid.UUID) -> int:
        """Count assignments for an asset."""
        pass
