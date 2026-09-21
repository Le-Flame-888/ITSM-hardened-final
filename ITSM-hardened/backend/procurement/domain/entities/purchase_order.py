"""
Purchase Order Entity
Represents a purchase order for procuring assets or services.
"""

import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException
from ..value_objects.po_status import POStatus


class PurchaseOrder(AggregateRoot):
    """
    Represents a purchase order for procuring assets or services.
    Manages PO lifecycle including creation, submission, approval,
    ordering, receiving, and cancellation.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        po_number: Optional[str] = None,
        supplier_id: Optional[uuid.UUID] = None,
        contract_id: Optional[uuid.UUID] = None,
        status: str = POStatus.DRAFT.value,
        order_date: Optional[datetime] = None,
        expected_delivery_date: Optional[datetime] = None,
        actual_delivery_date: Optional[datetime] = None,
        total_amount: Optional[float] = None,
        currency: str = 'MAD',
        items: Optional[List[Dict[str, Any]]] = None,
        billing_address: Optional[str] = None,
        shipping_address: Optional[str] = None,
        payment_terms: Optional[str] = None,
        notes: Optional[str] = None,
        requested_by_id: Optional[uuid.UUID] = None,
        approved_by_id: Optional[uuid.UUID] = None,
        approved_at: Optional[datetime] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.po_number = po_number
        self.supplier_id = supplier_id
        self.contract_id = contract_id
        self.status = status
        self.order_date = order_date
        self.expected_delivery_date = expected_delivery_date
        self.actual_delivery_date = actual_delivery_date
        self.total_amount = total_amount
        self.currency = currency
        self.items = items or []
        self.billing_address = billing_address
        self.shipping_address = shipping_address
        self.payment_terms = payment_terms
        self.notes = notes
        self.requested_by_id = requested_by_id
        self.approved_by_id = approved_by_id
        self.approved_at = approved_at
    
    def validate(self) -> None:
        """Validate purchase order data."""
        if not self.supplier_id:
            raise ValidationException("Supplier ID is required", field='supplier_id')
        
        try:
            POStatus.from_string(self.status)
        except ValueError:
            raise ValidationException(f"Invalid status: {self.status}", field='status')
        
        if self.order_date and self.expected_delivery_date:
            if self.order_date > self.expected_delivery_date:
                raise ValidationException(
                    "Expected delivery date must be after order date",
                    field='expected_delivery_date'
                )
        
        if self.total_amount is not None and self.total_amount < 0:
            raise ValidationException("Total amount cannot be negative", field='total_amount')
        
        if not self.items:
            raise ValidationException("Purchase order must have at least one item", field='items')
    
    def submit(self) -> None:
        """Submit the purchase order for approval."""
        if self.status != POStatus.DRAFT.value:
            raise ValidationException(
                f"Cannot submit PO with status: {self.status}"
            )
        
        self.status = POStatus.SUBMITTED.value
        self.order_date = datetime.utcnow()
        self.mark_as_updated()
    
    def approve(self, approved_by_id: uuid.UUID) -> None:
        """Approve the purchase order."""
        if self.status != POStatus.SUBMITTED.value:
            raise ValidationException(
                f"Cannot approve PO with status: {self.status}"
            )
        
        self.status = POStatus.APPROVED.value
        self.approved_by_id = approved_by_id
        self.approved_at = datetime.utcnow()
        self.mark_as_updated()
    
    def reject(self, reason: Optional[str] = None) -> None:
        """Reject the purchase order."""
        if self.status != POStatus.SUBMITTED.value:
            raise ValidationException(
                f"Cannot reject PO with status: {self.status}"
            )
        
        self.status = POStatus.REJECTED.value
        if reason:
            self.notes = f"{self.notes or ''}\n[Rejected: {reason}]".strip()
        self.mark_as_updated()
    
    def place_order(self) -> None:
        """Place the order with the supplier."""
        if self.status != POStatus.APPROVED.value:
            raise ValidationException(
                f"Cannot place order with status: {self.status}"
            )
        
        self.status = POStatus.ORDERED.value
        self.mark_as_updated()
    
    def mark_partially_received(self) -> None:
        """Mark the purchase order as partially received."""
        if self.status not in [POStatus.ORDERED.value, POStatus.PARTIALLY_RECEIVED.value]:
            raise ValidationException(
                f"Cannot mark as partially received with status: {self.status}"
            )
        
        self.status = POStatus.PARTIALLY_RECEIVED.value
        self.mark_as_updated()
    
    def mark_received(self) -> None:
        """Mark the purchase order as fully received."""
        if self.status not in [POStatus.ORDERED.value, POStatus.PARTIALLY_RECEIVED.value]:
            raise ValidationException(
                f"Cannot mark as received with status: {self.status}"
            )
        
        self.status = POStatus.RECEIVED.value
        self.actual_delivery_date = datetime.utcnow()
        self.mark_as_updated()
    
    def cancel(self, reason: Optional[str] = None) -> None:
        """Cancel the purchase order."""
        if not POStatus.from_string(self.status).can_be_cancelled():
            raise ValidationException(
                f"Cannot cancel PO with status: {self.status}"
            )
        
        self.status = POStatus.CANCELLED.value
        if reason:
            self.notes = f"{self.notes or ''}\n[Cancelled: {reason}]".strip()
        self.mark_as_updated()
    
    def is_overdue(self) -> bool:
        """Check if purchase order is overdue."""
        if not self.expected_delivery_date:
            return False
        return datetime.utcnow() > self.expected_delivery_date and not self.is_received()
    
    def is_received(self) -> bool:
        """Check if purchase order is received."""
        return self.status == POStatus.RECEIVED.value
    
    def get_delivery_delay_days(self) -> Optional[int]:
        """Get delivery delay in days."""
        if not self.expected_delivery_date or not self.actual_delivery_date:
            return None
        if self.actual_delivery_date <= self.expected_delivery_date:
            return 0
        return (self.actual_delivery_date - self.expected_delivery_date).days
    
    def to_dict(self) -> dict:
        """Convert purchase order to dictionary representation."""
        data = super().to_dict()
        data.update({
            'po_number': self.po_number,
            'supplier_id': str(self.supplier_id) if self.supplier_id else None,
            'contract_id': str(self.contract_id) if self.contract_id else None,
            'status': self.status,
            'order_date': self.order_date.isoformat() if self.order_date else None,
            'expected_delivery_date': self.expected_delivery_date.isoformat() if self.expected_delivery_date else None,
            'actual_delivery_date': self.actual_delivery_date.isoformat() if self.actual_delivery_date else None,
            'total_amount': self.total_amount,
            'currency': self.currency,
            'items': self.items,
            'billing_address': self.billing_address,
            'shipping_address': self.shipping_address,
            'payment_terms': self.payment_terms,
            'notes': self.notes,
            'requested_by_id': str(self.requested_by_id) if self.requested_by_id else None,
            'approved_by_id': str(self.approved_by_id) if self.approved_by_id else None,
            'approved_at': self.approved_at.isoformat() if self.approved_at else None,
            'is_overdue': self.is_overdue(),
            'is_received': self.is_received(),
            'delivery_delay_days': self.get_delivery_delay_days(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the purchase order."""
        return f"PurchaseOrder(id={self._id}, number={self.po_number}, status={self.status})"
