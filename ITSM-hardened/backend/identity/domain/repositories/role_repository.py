"""
Role Repository Interface
Defines the contract for role data access operations.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from identity.domain.entities.role import Role


class RoleRepository(Repository[Role]):
    """
    Repository interface for Role entity.
    Defines the contract for role data access operations.
    """
    
    def find_by_code(self, code: str) -> Optional[Role]:
        """Find a role by code."""
        pass
    
    def find_system_roles(self) -> List[Role]:
        """Find all system roles (non-deletable)."""
        pass
    
    def find_custom_roles(self) -> List[Role]:
        """Find all custom roles (deletable)."""
        pass
