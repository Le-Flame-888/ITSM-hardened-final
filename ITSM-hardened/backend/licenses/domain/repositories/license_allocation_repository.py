"""
License Allocation Repository Interface
Abstract repository for license allocations.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from ..entities.license_allocation import LicenseAllocation


class LicenseAllocationRepository(ABC):
    """
    Abstract repository for license allocations.
    Defines the contract for allocation data access.
    """
    
    @abstractmethod
    def save(self, allocation: LicenseAllocation) -> LicenseAllocation:
        """Save a license allocation."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[LicenseAllocation]:
        """Find a license allocation by ID."""
        pass
    
    @abstractmethod
    def find_by_license_id(self, license_id: uuid.UUID) -> List[LicenseAllocation]:
        """Find all allocations for a license."""
        pass
    
    @abstractmethod
    def find_by_asset_id(self, asset_id: uuid.UUID) -> List[LicenseAllocation]:
        """Find all allocations for an asset."""
        pass
    
    @abstractmethod
    def find_active_by_license_id(self, license_id: uuid.UUID) -> List[LicenseAllocation]:
        """Find active allocations for a license."""
        pass
    
    @abstractmethod
    def find_active_by_asset_id(self, asset_id: uuid.UUID) -> List[LicenseAllocation]:
        """Find active allocations for an asset."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[LicenseAllocation]:
        """Find all license allocations."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete a license allocation."""
        pass
    
    @abstractmethod
    def count_by_license_id(self, license_id: uuid.UUID) -> int:
        """Count allocations for a license."""
       pass
    
    @abstractmethod
    def count_active_by_license_id(self, license_id: uuid.UUID) -> int:
        """Count active allocations for a license."""
        pass
