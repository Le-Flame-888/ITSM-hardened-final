"""
Supplier Entity
Represents a supplier in the procurement system.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException


class Supplier(AggregateRoot):
    """
    Represents a supplier in the procurement system.
    Manages supplier information including contact details, ratings,
    and performance metrics.
    """
    
    class SupplierType:
        HARDWARE = 'hardware'
        SOFTWARE = 'software'
        SERVICES = 'services'
        MIXED = 'mixed'
        
        CHOICES = [
            (HARDWARE, 'Hardware'),
            (SOFTWARE, 'Software'),
            (SERVICES, 'Services'),
            (MIXED, 'Mixed'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        name: str = '',
        supplier_type: str = SupplierType.MIXED,
        contact_person: Optional[str] = None,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        address: Optional[str] = None,
        city: Optional[str] = None,
        country: str = 'Morocco',
        tax_id: Optional[str] = None,
        rating: float = 0.0,
        is_active: bool = True,
        notes: Optional[str] = None,
        created_by_id: Optional[uuid.UUID] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.name = name
        self.supplier_type = supplier_type
        self.contact_person = contact_person
        self.email = email
        self.phone = phone
        self.address = address
        self.city = city
        self.country = country
        self.tax_id = tax_id
        self.rating = rating
        self.is_active = is_active
        self.notes = notes
        self.created_by_id = created_by_id
    
    def validate(self) -> None:
        """Validate supplier data."""
        if not self.name or len(self.name.strip()) < 2:
            raise ValidationException("Name must be at least 2 characters", field='name')
        
        if self.supplier_type not in [s[0] for s in self.SupplierType.CHOICES]:
            raise ValidationException(f"Invalid supplier type: {self.supplier_type}", field='supplier_type')
        
        if self.rating < 0 or self.rating > 5:
            raise ValidationException("Rating must be between 0 and 5", field='rating')
        
        if self.email:
            if '@' not in self.email or '.' not in self.email:
                raise ValidationException("Invalid email format", field='email')
    
    def activate(self) -> None:
        """Activate the supplier."""
        self.is_active = True
        self.mark_as_updated()
    
    def deactivate(self) -> None:
        """Deactivate the supplier."""
        self.is_active = False
        self.mark_as_updated()
    
    def update_rating(self, new_rating: float) -> None:
        """Update the supplier rating."""
        if new_rating < 0 or new_rating > 5:
            raise ValidationException("Rating must be between 0 and 5", field='rating')
        
        self.rating = new_rating
        self.mark_as_updated()
    
    def is_preferred(self) -> bool:
        """Check if supplier is preferred (rating >= 4)."""
        return self.rating >= 4.0
    
    def to_dict(self) -> dict:
        """Convert supplier to dictionary representation."""
        data = super().to_dict()
        data.update({
            'name': self.name,
            'supplier_type': self.supplier_type,
            'contact_person': self.contact_person,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'city': self.city,
            'country': self.country,
            'tax_id': self.tax_id,
            'rating': self.rating,
            'is_active': self.is_active,
            'notes': self.notes,
            'created_by_id': str(self.created_by_id) if self.created_by_id else None,
            'is_preferred': self.is_preferred(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the supplier."""
        return f"Supplier(id={self._id}, name={self.name}, rating={self.rating})"
