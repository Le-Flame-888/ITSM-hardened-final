"""
Service Entity
Represents the service/department level (e.g., Service Réseau, Service Développement).
"""

import uuid
from typing import Optional
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException


class Service(Entity):
    """
    Service entity representing the service/department level.
    Belongs to a direction.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        direction_id: uuid.UUID = None,
        nom: str = '',
        code: str = '',
        chef: Optional[str] = None,
        description: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.direction_id = direction_id
        self.nom = nom
        self.code = code
        self.chef = chef
        self.description = description
    
    def validate(self) -> None:
        """Validate service data."""
        if not self.direction_id:
            raise ValidationException("Direction ID is required", field='direction_id')
        
        if not self.nom:
            raise ValidationException("Service name is required", field='nom')
        
        if not self.code:
            raise ValidationException("Service code is required", field='code')
    
    def to_dict(self) -> dict:
        """Convert service to dictionary representation."""
        data = super().to_dict()
        data.update({
            'direction_id': str(self.direction_id) if self.direction_id else None,
            'nom': self.nom,
            'code': self.code,
            'chef': self.chef,
            'description': self.description,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the service."""
        return f"Service(id={self._id}, nom={self.nom}, code={self.code})"
