"""
Supplier Repository Interface
Abstract repository for suppliers.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from ..entities.supplier import Supplier


class SupplierRepository(ABC):
    """
    Abstract repository for suppliers.
    Defines the contract for supplier data access.
    """
    
    @abstractmethod
    def save(self, supplier: Supplier) -> Supplier:
        """Save a supplier."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[Supplier]:
        """Find a supplier by ID."""
        pass
    
    @abstractmethod
    def find_by_name(self, name: str) -> List[Supplier]:
        """Find suppliers by name."""
        pass
    
    @abstractmethod
    def find_by_type(self, supplier_type: str) -> List[Supplier]:
        """Find suppliers by type."""
        pass
    
    @abstractmethod
    def find_active(self) -> List[Supplier]:
        """Find all active suppliers."""
        pass
    
    @abstractmethod
    def find_preferred(self) -> List[Supplier]:
        """Find all preferred suppliers (rating >= 4)."""
        pass
    
    @abstractmethod
    def find_by_country(self, country: str) -> List[Supplier]:
        """Find suppliers by country."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Supplier]:
        """Find all suppliers."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete a supplier."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total suppliers."""
        pass
    
    @abstractmethod
    def count_by_type(self, supplier_type: str) -> int:
        """Count suppliers by type."""
        pass
