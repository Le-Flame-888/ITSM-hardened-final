"""
Contract Repository Interface
Abstract repository for contracts.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from datetime import datetime
from ..entities.contract import Contract


class ContractRepository(ABC):
    """
    Abstract repository for contracts.
    Defines the contract for contract data access.
    """
    
    @abstractmethod
    def save(self, contract: Contract) -> Contract:
        """Save a contract."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[Contract]:
        """Find a contract by ID."""
        pass
    
    @abstractmethod
    def find_by_contract_number(self, contract_number: str) -> Optional[Contract]:
        """Find a contract by contract number."""
        pass
    
    @abstractmethod
    def find_by_supplier_id(self, supplier_id: uuid.UUID) -> List[Contract]:
        """Find contracts by supplier."""
        pass
    
    @abstractmethod
    def find_by_status(self, status: str) -> List[Contract]:
        """Find contracts by status."""
        pass
    
    @abstractmethod
    def find_by_type(self, contract_type: str) -> List[Contract]:
        """Find contracts by type."""
        pass
    
    @abstractmethod
    def find_active(self) -> List[Contract]:
        """Find all active contracts."""
        pass
    
    @abstractmethod
    def find_expiring_soon(self, days: int = 30) -> List[Contract]:
        """Find contracts expiring soon."""
        pass
    
    @abstractmethod
    def find_expired(self) -> List[Contract]:
        """Find expired contracts."""
        pass
    
    @abstractmethod
    def find_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[Contract]:
        """Find contracts within a date range."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Contract]:
        """Find all contracts."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete a contract."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total contracts."""
        pass
    
    @abstractmethod
    def count_by_status(self, status: str) -> int:
        """Count contracts by status."""
        pass
