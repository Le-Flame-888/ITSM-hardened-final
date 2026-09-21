"""
Permission Repository Interface
Defines the contract for permission data access operations.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from identity.domain.entities.permission import Permission


class PermissionRepository(Repository[Permission]):
    """
    Repository interface for Permission entity.
    Defines the contract for permission data access operations.
    """
    
    def find_by_code(self, code: str) -> Optional[Permission]:
        """Find a permission by code."""
        pass
    
    def find_by_resource(self, resource: str) -> List[Permission]:
        """Find all permissions for a specific resource."""
        pass
    
    def find_by_action(self, action: str) -> List[Permission]:
        """Find all permissions for a specific action."""
        pass
    
    def find_by_resource_and_action(self, resource: str, action: str) -> Optional[Permission]:
        """Find a permission by resource and action."""
        pass
