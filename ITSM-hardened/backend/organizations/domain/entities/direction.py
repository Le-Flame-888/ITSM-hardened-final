"""
Direction Entity
Represents the directorate level (e.g., DSI, DRH, Direction Communication).
"""

import uuid
from typing import Optional
from datetime import datetime
from decimal import Decimal
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException


class Direction(Entity):
    """
    Direction entity representing the directorate level.
    Can have sub-directions through the direction_parent field.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        ministry_id: uuid.UUID = None,
        nom: str = '',
        code: str = '',
        direction_parent_id: Optional[uuid.UUID] = None,
        responsable: Optional[str] = None,
        directeur: Optional[str] = None,
        budget: Optional[Decimal] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.ministry_id = ministry_id
        self.nom = nom
        self.code = code
        self.direction_parent_id = direction_parent_id
        self.responsable = responsable
        self.directeur = directeur
        self.budget = budget
    
    def validate(self) -> None:
        """Validate direction data."""
        if not self.ministry_id:
            raise ValidationException("Ministry ID is required", field='ministry_id')
        
        if not self.nom:
            raise ValidationException("Direction name is required", field='nom')
        
        if not self.code:
            raise ValidationException("Direction code is required", field='code')
        
        if self.budget is not None and self.budget < 0:
            raise ValidationException("Budget cannot be negative", field='budget')
    
    def is_sub_direction(self) -> bool:
        """Check if this is a sub-direction."""
        return self.direction_parent_id is not None
    
    def to_dict(self) -> dict:
        """Convert direction to dictionary representation."""
        data = super().to_dict()
        data.update({
            'ministry_id': str(self.ministry_id) if self.ministry_id else None,
            'nom': self.nom,
            'code': self.code,
            'direction_parent_id': str(self.direction_parent_id) if self.direction_parent_id else None,
            'responsable': self.responsable,
            'directeur': self.directeur,
            'budget': float(self.budget) if self.budget else None,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the direction."""
        return f"Direction(id={self._id}, nom={self.nom}, code={self.code})"
