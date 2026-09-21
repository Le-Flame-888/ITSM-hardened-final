"""
Warranty Entity
Represents warranty information for assets.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException


class Warranty(AggregateRoot):
    """
    Represents warranty information for assets.
    Manages warranty lifecycle including activation, expiration,
    claims, and renewal.
    """
    
    class WarrantyType:
        STANDARD = 'standard'
        EXTENDED = 'extended'
        MANUFACTURER = 'manufacturer'
        THIRD_PARTY = 'third_party'
        ON_SITE = 'on_site'
        
        CHOICES = [
            (STANDARD, 'Standard'),
            (EXTENDED, 'Extended'),
            (MANUFACTURER, 'Manufacturer'),
            (THIRD_PARTY, 'Third Party'),
            (ON_SITE, 'On-Site'),
        ]
    
    class WarrantyStatus:
        ACTIVE = 'active'
        EXPIRED = 'expired'
        VOIDED = 'voided'
        CLAIM_PENDING = 'claim_pending'
        CLAIM_APPROVED = 'claim_approved'
        CLAIM_REJECTED = 'claim_rejected'
        
        CHOICES = [
            (ACTIVE, 'Active'),
            (EXPIRED, 'Expired'),
            (VOIDED, 'Voided'),
            (CLAIM_PENDING, 'Claim Pending'),
            (CLAIM_APPROVED, 'Claim Approved'),
            (CLAIM_REJECTED, 'Claim Rejected'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        asset_id: Optional[uuid.UUID] = None,
        warranty_type: str = WarrantyType.STANDARD,
        status: str = WarrantyStatus.ACTIVE.value,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        provider: Optional[str] = None,
        contract_number: Optional[str] = None,
        coverage_details: Optional[str] = None,
        terms: Optional[str] = None,
        deductible: Optional[float] = None,
        currency: str = 'MAD',
        notes: Optional[str] = None,
        created_by_id: Optional[uuid.UUID] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.asset_id = asset_id
        self.warranty_type = warranty_type
        self.status = status
        self.start_date = start_date
        self.end_date = end_date
        self.provider = provider
        self.contract_number = contract_number
        self.coverage_details = coverage_details
        self.terms = terms
        self.deductible = deductible
        self.currency = currency
        self.notes = notes
        self.created_by_id = created_by_id
    
    def validate(self) -> None:
        """Validate warranty data."""
        if not self.asset_id:
            raise ValidationException("Asset ID is required", field='asset_id')
        
        if self.warranty_type not in [w[0] for w in self.WarrantyType.CHOICES]:
            raise ValidationException(f"Invalid warranty type: {self.warranty_type}", field='warranty_type')
        
        if self.status not in [s[0] for s in self.WarrantyStatus.CHOICES]:
            raise ValidationException(f"Invalid status: {self.status}", field='status')
        
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationException("End date must be after start date", field='end_date')
        
        if self.deductible is not None and self.deductible < 0:
            raise ValidationException("Deductible cannot be negative", field='deductible')
    
    def expire(self) -> None:
        """Mark the warranty as expired."""
        self.status = self.WarrantyStatus.EXPIRED.value
        self.mark_as_updated()
    
    def void(self, reason: Optional[str] = None) -> None:
        """Void the warranty."""
        self.status = self.WarrantyStatus.VOIDED.value
        if reason:
            self.notes = f"{self.notes or ''}\n[Voided: {reason}]".strip()
        self.mark_as_updated()
    
    def submit_claim(self) -> None:
        """Submit a warranty claim."""
        if self.status != self.WarrantyStatus.ACTIVE.value:
            raise ValidationException(
                f"Cannot submit claim with status: {self.status}"
            )
        
        self.status = self.WarrantyStatus.CLAIM_PENDING.value
        self.mark_as_updated()
    
    def approve_claim(self) -> None:
        """Approve a warranty claim."""
        if self.status != self.WarrantyStatus.CLAIM_PENDING.value:
            raise ValidationException(
                f"Cannot approve claim with status: {self.status}"
            )
        
        self.status = self.WarrantyStatus.CLAIM_APPROVED.value
        self.mark_as_updated()
    
    def reject_claim(self, reason: Optional[str] = None) -> None:
        """Reject a warranty claim."""
        if self.status != self.WarrantyStatus.CLAIM_PENDING.value:
            raise ValidationException(
                f"Cannot reject claim with status: {self.status}"
            )
        
        self.status = self.WarrantyStatus.CLAIM_REJECTED.value
        if reason:
            self.notes = f"{self.notes or ''}\n[Claim Rejected: {reason}]".strip()
        self.mark_as_updated()
    
    def is_active(self) -> bool:
        """Check if warranty is currently active."""
        if self.status != self.WarrantyStatus.ACTIVE.value:
            return False
        
        if self.start_date and self.start_date > datetime.utcnow():
            return False
        
        if self.end_date and self.end_date < datetime.utcnow():
            return False
        
        return True
    
    def is_expired(self) -> bool:
        """Check if warranty is expired."""
        if not self.end_date:
            return False
        return datetime.utcnow() > self.end_date
    
    def is_expiring_soon(self, days: int = 30) -> bool:
        """Check if warranty is expiring soon."""
        if not self.end_date or not self.is_active():
            return False
        days_until_expiration = (self.end_date - datetime.utcnow()).days
        return 0 <= days_until_expiration <= days
    
    def get_remaining_days(self) -> Optional[int]:
        """Get remaining warranty days."""
        if not self.end_date:
            return None
        remaining = (self.end_date - datetime.utcnow()).days
        return remaining if remaining > 0 else 0
    
    def get_coverage_percentage(self) -> float:
        """Get coverage percentage based on time elapsed."""
        if not self.start_date or not self.end_date:
            return 100.0
        
        total_days = (self.end_date - self.start_date).days
        if total_days <= 0:
            return 100.0
        
        elapsed_days = (datetime.utcnow() - self.start_date).days
        remaining_percentage = ((total_days - elapsed_days) / total_days) * 100
        return max(0.0, min(100.0, remaining_percentage))
    
    def to_dict(self) -> dict:
        """Convert warranty to dictionary representation."""
        data = super().to_dict()
        data.update({
            'asset_id': str(self.asset_id) if self.asset_id else None,
            'warranty_type': self.warranty_type,
            'status': self.status,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'provider': self.provider,
            'contract_number': self.contract_number,
            'coverage_details': self.coverage_details,
            'terms': self.terms,
            'deductible': self.deductible,
            'currency': self.currency,
            'notes': self.notes,
            'created_by_id': str(self.created_by_id) if self.created_by_id else None,
            'is_active': self.is_active(),
            'is_expired': self.is_expired(),
            'is_expiring_soon': self.is_expiring_soon(),
            'remaining_days': self.get_remaining_days(),
            'coverage_percentage': self.get_coverage_percentage(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the warranty."""
        return f"Warranty(id={self._id}, asset_id={self.asset_id}, status={self.status})"
