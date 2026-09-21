"""
Authorization Service
Domain service for authorization operations.
"""

import uuid
from typing import List
from core.domain.exceptions import ValidationException, AuthorizationException
from identity.domain.entities.user import User
from identity.domain.entities.role import Role
from identity.domain.entities.permission import Permission
from identity.domain.repositories.user_repository import UserRepository
from identity.domain.repositories.role_repository import RoleRepository
from identity.domain.repositories.permission_repository import PermissionRepository


class AuthorizationService:
    """
    Domain service for authorization operations.
    Handles role-based access control and permission checking.
    """
    
    def __init__(
        self,
        user_repository: UserRepository,
        role_repository: RoleRepository,
        permission_repository: PermissionRepository
    ):
        self._user_repository = user_repository
        self._role_repository = role_repository
        self._permission_repository = permission_repository
    
    def check_permission(self, user_id: uuid.UUID, permission_code: str) -> bool:
        """
        Check if a user has a specific permission.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        if not user.is_active:
            return False
        
        # Super admins have all permissions
        if user.role == User.Role.SUPER_ADMIN:
            return True
        
        # For now, we'll implement a simple role-based check
        # In a full implementation, this would check role-permission mappings
        # and user-specific permission overrides
        
        # IT admins can manage users, assets, and view audit logs
        if user.role == User.Role.IT_ADMIN:
            if permission_code in ['user_manage', 'asset_manage', 'audit_view']:
                return True
        
        # Service managers can manage assets in their service
        if user.role == User.Role.SERVICE_MANAGER:
            if permission_code in ['asset_view', 'asset_assign']:
                return True
        
        # IT operators can view and update assets
        if user.role == User.Role.IT_OPERATOR:
            if permission_code in ['asset_view', 'asset_update']:
                return True
        
        # Auditors can view audit logs
        if user.role == User.Role.AUDITOR:
            if permission_code == 'audit_view':
                return True
        
        # Employees can only view assets
        if user.role == User.Role.EMPLOYEE:
            if permission_code == 'asset_view':
                return True
        
        return False
    
    def check_role(self, user_id: uuid.UUID, role: str) -> bool:
        """
        Check if a user has a specific role.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        return user.role == role
    
    def can_manage_users(self, user_id: uuid.UUID) -> bool:
        """
        Check if a user can manage other users.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        return user.can_manage_users()
    
    def can_view_audit(self, user_id: uuid.UUID) -> bool:
        """
        Check if a user can view audit logs.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        return user.can_view_audit()
    
    def is_admin(self, user_id: uuid.UUID) -> bool:
        """
        Check if a user has admin role.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        return user.is_admin()
    
    def get_user_permissions(self, user_id: uuid.UUID) -> List[str]:
        """
        Get all permissions for a user based on their role.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        if not user.is_active:
            return []
        
        # Super admins have all permissions
        if user.role == User.Role.SUPER_ADMIN:
            return ['all']
        
        # Return role-specific permissions
        permissions = []
        
        if user.role == User.Role.IT_ADMIN:
            permissions = ['user_manage', 'asset_manage', 'audit_view', 'user_view', 'asset_view', 'asset_update', 'asset_delete']
        elif user.role == User.Role.SERVICE_MANAGER:
            permissions = ['asset_view', 'asset_assign', 'asset_update']
        elif user.role == User.Role.IT_OPERATOR:
            permissions = ['asset_view', 'asset_update']
        elif user.role == User.Role.AUDITOR:
            permissions = ['audit_view']
        elif user.role == User.Role.EMPLOYEE:
            permissions = ['asset_view']
        
        return permissions
