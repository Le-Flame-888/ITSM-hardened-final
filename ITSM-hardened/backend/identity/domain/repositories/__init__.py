"""
Identity Domain Repository Interfaces
Defines repository interfaces for identity domain entities.
"""

from .user_repository import UserRepository
from .role_repository import RoleRepository
from .permission_repository import PermissionRepository

__all__ = [
    'UserRepository',
    'RoleRepository',
    'PermissionRepository',
]
