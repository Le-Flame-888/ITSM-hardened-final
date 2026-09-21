"""
Contract Entity
Represents a procurement contract with a supplier.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException
from ..value_objects.contract_status import ContractStatus


class Contract(AggregateRoot):
    """
    Represents a procurement contract with a supplier.
    Manages contract lifecycle including creation, approval, activation,
    expiration, and renewal.
    """
    
    class ContractType:
        PURCHASE = 'purchase'
        SERVICE = 'service'
        MAINTENANCE = 'maintenance'
        LEASE = 'lease'
        SUPPORT = 'support'
        
        CHOICES = [
            (PURCHASE, 'Purchase'),
            (SERVICE, 'Service'),
            (MAINTENANCE, 'Maintenance'),
            (LEASE, 'Lease'),
            (SUPPORT, 'Support'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        contract_number: Optional[str] = None,
        supplier_id: Optional[uuid.UUID] = None,
        contract_type: str = ContractType.PURCHASE,
        status: str = ContractStatus.DRAFT.value,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        value: Optional[float] = None,
        currency: str = 'MAD',
        description: Optional[str] = None,
        terms_and_conditions: Optional[str] = None,
        renewal_option: bool = False,
        auto_renew: bool = False,
        notice_period_days: int = 30,
        approved_by_id: Optional[uuid.UUID] = None,
        approved_at: Optional[datetime] = None,
        notes: Optional[str] = None,
        created_by_id: Optional[uuid.UUID] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.contract_number = contract_number
        self.supplier_id = supplier_id
        self.contract_type = contract_type
        self.status = status
        self.start_date = start_date
        self.end_date = end_date
        self.value = value
        self.currency = currency
        self.description = description
        self.terms_and_conditions = terms_and_conditions
        self.renewal_option = renewal_option
        self.auto_renew = auto_renew
        self.notice_period_days = notice_period_days
        self.approved_by_id = approved_by_id
        self.approved_at = approved_at
        self.notes = notes
        self.created_by_id = created_by_id
    
    def validate(self) -> None:
        """Validate contract data."""
        if not self.supplier_id:
            raise ValidationException("Supplier ID is required", field='supplier_id')
        
        if self.contract_type not in [c[0] for c in self.ContractType.CHOICES]:
            raise ValidationException(f"Invalid contract type: {self.contract_type}", field='contract_type')
        
        try:
            ContractStatus.from_string(self.status)
        except ValueError:
            raise ValidationException(f"Invalid status: {self.status}", field='status')
        
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationException("End date must be after start date", field='end_date')
        
        if self.value is not None and self.value < 0:
            raise ValidationException("Value cannot be negative", field='value')
        
        if self.notice_period_days < 0:
            raise ValidationException("Notice period cannot be negative", field='notice_period_days')
    
    def submit_for_approval(self) -> None:
        """Submit contract for approval."""
        if self.status != ContractStatus.DRAFT.value:
            raise ValidationException(
                f"Cannot submit contract with status: {self.status}"
            )
        
        self.status = ContractStatus.PENDING_APPROVAL.value
        self.mark_as_updated()
    
    def approve(self, approved_by_id: uuid.UUID) -> None:
        """Approve the contract."""
        if self.status != ContractStatus.PENDING_APPROVAL.value:
            raise ValidationException(
                f"Cannot approve contract with status: {self.status}"
            )
        
        self.status = ContractStatus.ACTIVE.value
        self.approved_by_id = approved_by_id
        self.approved_at = datetime.utcnow()
        self.mark_as_updated()
    
    def activate(self) -> None:
        """Activate the contract."""
        if self.status != ContractStatus.PENDING_APPROVAL.value:
            raise ValidationException(
                f"Cannot activate contract with status: {self.status}"
            )
        
        self.status = ContractStatus.ACTIVE.value
        self.mark_as_updated()
    
    def expire(self) -> None:
        """Mark the contract as expired."""
        self.status = ContractStatus.EXPIRED.value
        self.mark_as_updated()
    
    def terminate(self, reason: Optional[str] = None) -> None:
        """Terminate the contract."""
        if self.status != ContractStatus.ACTIVE.value:
            raise ValidationException(
                f"Cannot terminate contract with status: {self.status}"
            )
        
        self.status = ContractStatus.TERMINATED.value
        if reason:
            self.notes = f"{self.notes or ''}\n[Terminated: {reason}]".strip()
        self.mark_as_updated()
    
    def renew(self, new_end_date: datetime) -> None:
        """Renew the contract."""
        if not self.renewal_option:
            raise ValidationException("Contract does not have renewal option")
        
        self.status = ContractStatus.RENEWED.value
        self.end_date = new_end_date
        self.mark_as_updated()
    
    def is_active(self) -> bool:
        """Check if contract is currently active."""
        if self.status != ContractStatus.ACTIVE.value:
            return False
        
        if self.start_date and self.start_date > datetime.utcnow():
            return False
        
        if self.end_date and self.end_date < datetime.utcnow():
            return False
        
        return True
    
    def is_expiring_soon(self, days: int = 30) -> bool:
        """Check if contract is expiring soon."""
        if not self.end_date or not self.is_active():
            return False
        days_until_expiration = (self.end_date - datetime.utcnow()).days
        return 0 <= days_until_expiration <= days
    
    def get_duration_days(self) -> Optional[int]:
        """Get contract duration in days."""
        if not self.start_date or not self.end_date:
            return None
        return (self.end_date - self.start_date).days
    
    def to_dict(self) -> dict:
        """Convert contract to dictionary representation."""
        data = super().to_dict()
        data.update({
            'contract_number': self.contract_number,
            'supplier_id': str(self.supplier_id) if self.supplier_id else None,
            'contract_type': self.contract_type,
            'status': self.status,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'value': self.value,
            'currency': self.currency,
            'description': self.description,
            'terms_and_conditions': self.terms_and_conditions,
            'renewal_option': self.renewal_option,
            'auto_renew': self.auto_renew,
            'notice_period_days': self.notice_period_days,
            'approved_by_id': str(self.approved_by_id) if self.approved_by_id else None,
            'approved_at': self.approved_at.isoformat() if self.approved_at else None,
            'notes': self.notes,
            'created_by_id': str(self.created_by_id) if self.created_by_id else None,
            'is_active': self.is_active(),
            'is_expiring_soon': self.is_expiring_soon(),
            'duration_days': self.get_duration_days(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the contract."""
        return f"Contract(id={self._id}, number={self.contract_number}, status={self.status})"
