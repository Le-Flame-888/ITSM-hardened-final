"""
Purchase Order Repository Interface
Abstract repository for purchase orders.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from datetime import datetime
from ..entities.purchase_order import PurchaseOrder


class PurchaseOrderRepository(ABC):
    """
    Abstract repository for purchase orders.
    Defines the contract for PO data access.
    """
    
    @abstractmethod
    def save(self, po: PurchaseOrder) -> PurchaseOrder:
        """Save a purchase order."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[PurchaseOrder]:
        """Find a purchase order by ID."""
        pass
    
    @abstractmethod
    def find_by_po_number(self, po_number: str) -> Optional[PurchaseOrder]:
        """Find a purchase order by PO number."""
        pass
    
    @abstractmethod
    def find_by_supplier_id(self, supplier_id: uuid.UUID) -> List[PurchaseOrder]:
        """Find purchase orders by supplier."""
        pass
    
    @abstractmethod
    def find_by_contract_id(self, contract_id: uuid.UUID) -> List[PurchaseOrder]:
        """Find purchase orders by contract."""
        pass
    
    @abstractmethod
    def find_by_status(self, status: str) -> List[PurchaseOrder]:
        """Find purchase orders by status."""
        pass
    
    @abstractmethod
    def find_by_requested_by(self, requested_by_id: uuid.UUID) -> List[PurchaseOrder]:
        """Find purchase orders requested by a user."""
        pass
    
    @abstractmethod
    def find_pending_approval(self) -> List[PurchaseOrder]:
        """Find purchase orders pending approval."""
        pass
    
    @abstractmethod
    def find_overdue(self) -> List[PurchaseOrder]:
        """Find overdue purchase orders."""
        pass
    
    @abstractmethod
    def find_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[PurchaseOrder]:
        """Find purchase orders within a date range."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[PurchaseOrder]:
        """Find all purchase orders."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete a purchase order."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total purchase orders."""
        pass
    
    @abstractmethod
    def count_by_status(self, status: str) -> int:
        """Count purchase orders by status."""
        pass
