"""
Ministry Entity
Represents the top-level organizational unit (e.g., Ministry of Tourism).
"""

import uuid
from typing import Optional
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException


class Ministry(Entity):
    """
    Ministry entity representing the top-level organizational unit.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        nom: str = '',
        code: str = '',
        adresse: Optional[str] = None,
        telephone: Optional[str] = None,
        email: Optional[str] = None,
        ministre: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.nom = nom
        self.code = code
        self.adresse = adresse
        self.telephone = telephone
        self.email = email
        self.ministre = ministre
    
    def validate(self) -> None:
        """Validate ministry data."""
        if not self.nom:
            raise ValidationException("Ministry name is required", field='nom')
        
        if not self.code:
            raise ValidationException("Ministry code is required", field='code')
    
    def to_dict(self) -> dict:
        """Convert ministry to dictionary representation."""
        data = super().to_dict()
        data.update({
            'nom': self.nom,
            'code': self.code,
            'adresse': self.adresse,
            'telephone': self.telephone,
            'email': self.email,
            'ministre': self.ministre,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the ministry."""
        return f"Ministry(id={self._id}, nom={self.nom}, code={self.code})"
