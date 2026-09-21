"""
Role Entity
Represents a role in the identity domain.
"""

import uuid
from typing import Optional
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException


class Role(Entity):
    """
    Role entity representing a system role for RBAC.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        code: str = '',
        name: str = '',
        description: Optional[str] = None,
        is_system_role: bool = False,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.code = code
        self.name = name
        self.description = description
        self.is_system_role = is_system_role
    
    def validate(self) -> None:
        """Validate role data."""
        if not self.code:
            raise ValidationException("Role code is required", field='code')
        
        if not self.name:
            raise ValidationException("Role name is required", field='name')
    
    def can_be_deleted(self) -> bool:
        """Check if role can be deleted (system roles cannot)."""
        return not self.is_system_role
    
    def to_dict(self) -> dict:
        """Convert role to dictionary representation."""
        data = super().to_dict()
        data.update({
            'code': self.code,
            'name': self.name,
            'description': self.description,
            'is_system_role': self.is_system_role,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the role."""
        return f"Role(id={self._id}, code={self.code}, name={self.name})"
