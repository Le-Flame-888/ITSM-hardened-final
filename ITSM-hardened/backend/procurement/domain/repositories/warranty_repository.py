"""
Warranty Repository Interface
Abstract repository for warranties.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from ..entities.warranty import Warranty


class WarrantyRepository(ABC):
    """
    Abstract repository for warranties.
    Defines the contract for warranty data access.
    """
    
    @abstractmethod
    def save(self, warranty: Warranty) -> Warranty:
        """Save a warranty."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[Warranty]:
        """Find a warranty by ID."""
        pass
    
    @abstractmethod
    def find_by_asset_id(self, asset_id: uuid.UUID) -> List[Warranty]:
        """Find warranties by asset."""
        pass
    
    @abstractmethod
    def find_by_provider(self, provider: str) -> List[Warranty]:
        """Find warranties by provider."""
        pass
    
    @abstractmethod
    def find_by_status(self, status: str) -> List[Warranty]:
        """Find warranties by status."""
        pass
    
    @abstractmethod
    def find_by_type(self, warranty_type: str) -> List[Warranty]:
        """Find warranties by type."""
        pass
    
    @abstractmethod
    def find_active(self) -> List[Warranty]:
        """Find all active warranties."""
        pass
    
    @abstractmethod
    def find_expired(self) -> List[Warranty]:
        """Find expired warranties."""
        pass
    
    @abstractmethod
    def find_expiring_soon(self, days: int = 30) -> List[Warranty]:
        """Find warranties expiring soon."""
        pass
    
    @abstractmethod
    def find_by_contract_number(self, contract_number: str) -> List[Warranty]:
        """Find warranties by contract number."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Warranty]:
        """Find all warranties."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete a warranty."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total warranties."""
        pass
    
    @abstractmethod
    def count_by_status(self, status: str) -> int:
        """Count warranties by status."""
        pass
