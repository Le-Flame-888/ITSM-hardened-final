"""
Permission Entity
Represents a permission in the identity domain.
"""

import uuid
from typing import Optional
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException


class Permission(Entity):
    """
    Permission entity representing a system permission for fine-grained access control.
    """
    
    class Resource:
        ASSET = 'asset'
        USER = 'user'
        DASHBOARD = 'dashboard'
        AUDIT = 'audit'
        REPORT = 'report'
        ASSIGNMENT = 'assignment'
        MAINTENANCE = 'maintenance'
        PROCUREMENT = 'procurement'
        
        CHOICES = [
            (ASSET, 'Asset'),
            (USER, 'User'),
            (DASHBOARD, 'Dashboard'),
            (AUDIT, 'Audit'),
            (REPORT, 'Report'),
            (ASSIGNMENT, 'Assignment'),
            (MAINTENANCE, 'Maintenance'),
            (PROCUREMENT, 'Procurement'),
        ]
    
    class Action:
        CREATE = 'create'
        READ = 'read'
        UPDATE = 'update'
        DELETE = 'delete'
        APPROVE = 'approve'
        EXPORT = 'export'
        
        CHOICES = [
            (CREATE, 'Create'),
            (READ, 'Read'),
            (UPDATE, 'Update'),
            (DELETE, 'Delete'),
            (APPROVE, 'Approve'),
            (EXPORT, 'Export'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        code: str = '',
        resource: str = '',
        action: str = '',
        description: str = '',
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.code = code
        self.resource = resource
        self.action = action
        self.description = description
    
    def validate(self) -> None:
        """Validate permission data."""
        if not self.code:
            raise ValidationException("Permission code is required", field='code')
        
        if not self.resource:
            raise ValidationException("Resource is required", field='resource')
        
        if self.resource not in [r[0] for r in self.Resource.CHOICES]:
            raise ValidationException(f"Invalid resource: {self.resource}", field='resource')
        
        if not self.action:
            raise ValidationException("Action is required", field='action')
        
        if self.action not in [a[0] for a in self.Action.CHOICES]:
            raise ValidationException(f"Invalid action: {self.action}", field='action')
    
    def get_full_code(self) -> str:
        """Get the full permission code (e.g., 'asset_read')."""
        return f"{self.action}_{self.resource}"
    
    def to_dict(self) -> dict:
        """Convert permission to dictionary representation."""
        data = super().to_dict()
        data.update({
            'code': self.code,
            'resource': self.resource,
            'action': self.action,
            'description': self.description,
            'full_code': self.get_full_code(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the permission."""
        return f"Permission(id={self._id}, code={self.code}, resource={self.resource}, action={self.action})"
