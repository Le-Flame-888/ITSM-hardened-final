"""
Software License Repository Interface
Abstract repository for software licenses.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from datetime import datetime
from ..entities.software_license import SoftwareLicense


class SoftwareLicenseRepository(ABC):
    """
    Abstract repository for software licenses.
    Defines the contract for license data access.
    """
    
    @abstractmethod
    def save(self, license: SoftwareLicense) -> SoftwareLicense:
        """Save a software license."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[SoftwareLicense]:
        """Find a software license by ID."""
        pass
    
    @abstractmethod
    def find_by_software_name(self, software_name: str) -> List[SoftwareLicense]:
        """Find software licenses by software name."""
        pass
    
    @abstractmethod
    def find_by_publisher(self, publisher: str) -> List[SoftwareLicense]:
        """Find software licenses by publisher."""
        pass
    
    @abstractmethod
    def find_by_status(self, status: str) -> List[SoftwareLicense]:
        """Find software licenses with a specific status."""
        pass
    
    @abstractmethod
    def find_by_license_type(self, license_type: str) -> List[SoftwareLicense]:
        """Find software licenses with a specific type."""
        pass
    
    @abstractmethod
    def find_expiring_soon(self, days: int = 30) -> List[SoftwareLicense]:
        """Find software licenses expiring soon."""
        pass
    
    @abstractmethod
    def find_expired(self) -> List[SoftwareLicense]:
        """Find expired software licenses."""
        pass
    
    @abstractmethod
    def find_with_available_seats(self) -> List[SoftwareLicense]:
        """Find software licenses with available seats."""
        pass
    
    @abstractmethod
    def find_by_asset_id(self, asset_id: uuid.UUID) -> List[SoftwareLicense]:
        """Find software licenses allocated to an asset."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[SoftwareLicense]:
        """Find all software licenses."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete a software license."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total software licenses."""
        pass
    
    @abstractmethod
    def count_by_status(self, status: str) -> int:
        """Count software licenses by status."""
        pass
    
    @abstractmethod
    def count_by_type(self, license_type: str) -> int:
        """Count software licenses by type."""
        pass
