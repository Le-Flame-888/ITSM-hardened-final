"""
Office Entity
Represents the office/bureau level (physical office space).
"""

import uuid
from typing import Optional
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException


class Office(Entity):
    """
    Office entity representing physical office space.
    Belongs to a service.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        service_id: uuid.UUID = None,
        nom: str = '',
        code: str = '',
        capacite: int = 0,
        telephone: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.service_id = service_id
        self.nom = nom
        self.code = code
        self.capacite = capacite
        self.telephone = telephone
    
    def validate(self) -> None:
        """Validate office data."""
        if not self.service_id:
            raise ValidationException("Service ID is required", field='service_id')
        
        if not self.nom:
            raise ValidationException("Office name is required", field='nom')
        
        if not self.code:
            raise ValidationException("Office code is required", field='code')
        
        if self.capacite < 0:
            raise ValidationException("Capacity cannot be negative", field='capacite')
    
    def to_dict(self) -> dict:
        """Convert office to dictionary representation."""
        data = super().to_dict()
        data.update({
            'service_id': str(self.service_id) if self.service_id else None,
            'nom': self.nom,
            'code': self.code,
            'capacite': self.capacite,
            'telephone': self.telephone,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the office."""
        return f"Office(id={self._id}, nom={self.nom}, code={self.code})"
