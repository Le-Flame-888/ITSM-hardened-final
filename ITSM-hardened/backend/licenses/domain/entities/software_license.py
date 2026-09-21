"""
Software License Entity
Represents a software license for tracking and management.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException
from ..value_objects.license_type import LicenseType
from ..value_objects.license_status import LicenseStatus


class SoftwareLicense(AggregateRoot):
    """
    Represents a software license for tracking and management.
    Manages the lifecycle of software licenses including creation,
    activation, expiration, renewal, and revocation.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        license_key: Optional[str] = None,
        software_name: str = '',
        publisher: str = '',
        version: Optional[str] = None,
        license_type: str = LicenseType.PERPETUAL.value,
        status: str = LicenseStatus.ACTIVE.value,
        total_seats: int = 1,
        used_seats: int = 0,
        purchase_date: Optional[datetime] = None,
        expiration_date: Optional[datetime] = None,
        renewal_date: Optional[datetime] = None,
        cost: Optional[float] = None,
        currency: str = 'USD',
        support_level: Optional[str] = None,
        notes: Optional[str] = None,
        purchased_by_id: Optional[uuid.UUID] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.license_key = license_key
        self.software_name = software_name
        self.publisher = publisher
        self.version = version
        self.license_type = license_type
        self.status = status
        self.total_seats = total_seats
        self.used_seats = used_seats
        self.purchase_date = purchase_date
        self.expiration_date = expiration_date
        self.renewal_date = renewal_date
        self.cost = cost
        self.currency = currency
        self.support_level = support_level
        self.notes = notes
        self.purchased_by_id = purchased_by_id
    
    def validate(self) -> None:
        """Validate software license data."""
        if not self.software_name:
            raise ValidationException("Software name is required", field='software_name')
        
        if not self.publisher:
            raise ValidationException("Publisher is required", field='publisher')
        
        if self.total_seats < 1:
            raise ValidationException("Total seats must be at least 1", field='total_seats')
        
        if self.used_seats < 0:
            raise ValidationException("Used seats cannot be negative", field='used_seats')
        
        if self.used_seats > self.total_seats:
            raise ValidationException(
                "Used seats cannot exceed total seats",
                field='used_seats'
            )
        
        try:
            LicenseType.from_string(self.license_type)
        except ValueError:
            raise ValidationException(f"Invalid license type: {self.license_type}", field='license_type')
        
        try:
            LicenseStatus.from_string(self.status)
        except ValueError:
            raise ValidationException(f"Invalid status: {self.status}", field='status')
        
        # Validate dates
        if self.purchase_date and self.expiration_date:
            if self.purchase_date > self.expiration_date:
                raise ValidationException(
                    "Expiration date must be after purchase date",
                    field='expiration_date'
                )
        
        if self.cost is not None and self.cost < 0:
            raise ValidationException("Cost cannot be negative", field='cost')
    
    def allocate_seat(self, asset_id: uuid.UUID) -> None:
        """Allocate a license seat to an asset."""
        if self.status != LicenseStatus.ACTIVE.value:
            raise ValidationException(
                f"Cannot allocate seat for license with status: {self.status}"
            )
        
        if self.used_seats >= self.total_seats:
            raise ValidationException("No available seats")
        
        if self.is_expired():
            raise ValidationException("Cannot allocate seat for expired license")
        
        self.used_seats += 1
        self.mark_as_updated()
    
    def deallocate_seat(self) -> None:
        """Deallocate a license seat."""
        if self.used_seats <= 0:
            raise ValidationException("No seats to deallocate")
        
        self.used_seats -= 1
        self.mark_as_updated()
    
    def expire(self) -> None:
        """Mark the license as expired."""
        self.status = LicenseStatus.EXPIRED.value
        self.mark_as_updated()
    
    def suspend(self, reason: Optional[str] = None) -> None:
        """Suspend the license."""
        if self.status != LicenseStatus.ACTIVE.value:
            raise ValidationException(
                f"Cannot suspend license with status: {self.status}"
            )
        
        self.status = LicenseStatus.SUSPENDED.value
        if reason:
            self.notes = f"{self.notes or ''}\n[Suspended: {reason}]".strip()
        self.mark_as_updated()
    
    def activate(self) -> None:
        """Activate the license."""
        if self.status != LicenseStatus.SUSPENDED.value:
            raise ValidationException(
                f"Cannot activate license with status: {self.status}"
            )
        
        self.status = LicenseStatus.ACTIVE.value
        self.mark_as_updated()
    
    def revoke(self, reason: Optional[str] = None) -> None:
        """Revoke the license."""
        self.status = LicenseStatus.REVOKED.value
        if reason:
            self.notes = f"{self.notes or ''}\n[Revoked: {reason}]".strip()
        self.mark_as_updated()
    
    def renew(self, new_expiration_date: datetime) -> None:
        """Renew the license."""
        if not LicenseType.from_string(self.license_type).requires_renewal():
            raise ValidationException("This license type does not require renewal")
        
        self.expiration_date = new_expiration_date
        self.status = LicenseStatus.ACTIVE.value
        self.mark_as_updated()
    
    def is_expired(self) -> bool:
        """Check if license is expired."""
        if not self.expiration_date:
            return False
        return datetime.utcnow() > self.expiration_date
    
    def is_expiring_soon(self, days: int = 30) -> bool:
        """Check if license is expiring soon."""
        if not self.expiration_date:
            return False
        days_until_expiration = (self.expiration_date - datetime.utcnow()).days
        return 0 <= days_until_expiration <= days
    
    def has_available_seats(self) -> bool:
        """Check if license has available seats."""
        return self.used_seats < self.total_seats
    
    def get_available_seats(self) -> int:
        """Get the number of available seats."""
        return self.total_seats - self.used_seats
    
    def get_utilization_rate(self) -> float:
        """Get the utilization rate as percentage."""
        if self.total_seats == 0:
            return 0.0
        return (self.used_seats / self.total_seats) * 100
    
    def to_dict(self) -> dict:
        """Convert software license to dictionary representation."""
        data = super().to_dict()
        data.update({
            'license_key': self.license_key,
            'software_name': self.software_name,
            'publisher': self.publisher,
            'version': self.version,
            'license_type': self.license_type,
            'status': self.status,
            'total_seats': self.total_seats,
            'used_seats': self.used_seats,
            'available_seats': self.get_available_seats(),
            'purchase_date': self.purchase_date.isoformat() if self.purchase_date else None,
            'expiration_date': self.expiration_date.isoformat() if self.expiration_date else None,
            'renewal_date': self.renewal_date.isoformat() if self.renewal_date else None,
            'cost': self.cost,
            'currency': self.currency,
            'support_level': self.support_level,
            'notes': self.notes,
            'purchased_by_id': str(self.purchased_by_id) if self.purchased_by_id else None,
            'is_expired': self.is_expired(),
            'is_expiring_soon': self.is_expiring_soon(),
            'utilization_rate': self.get_utilization_rate(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the software license."""
        return f"SoftwareLicense(id={self._id}, name={self.software_name}, status={self.status})"
