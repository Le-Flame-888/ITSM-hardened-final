"""
User Repository Interface
Defines the contract for user data access operations.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from identity.domain.entities.user import User


class UserRepository(Repository[User]):
    """
    Repository interface for User entity.
    Defines the contract for user data access operations.
    """
    
    def find_by_email(self, email: str) -> Optional[User]:
        """Find a user by email address."""
        pass
    
    def find_by_username(self, username: str) -> Optional[User]:
        """Find a user by username."""
        pass
    
    def find_by_role(self, role: str) -> List[User]:
        """Find all users with a specific role."""
        pass
    
    def find_by_organization(
        self,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None
    ) -> List[User]:
        """Find users by organization hierarchy."""
        pass
    
    def find_active_users(self) -> List[User]:
        """Find all active users."""
        pass
    
    def find_locked_users(self) -> List[User]:
        """Find all locked users."""
        pass
    
    def find_users_with_mfa_enabled(self) -> List[User]:
        """Find all users with MFA enabled."""
        pass
    
    def find_users_expiring_licenses(self, days: int = 30) -> List[User]:
        """Find users with license alerts enabled who should be notified of expiring licenses."""
        pass
    
    def find_users_expiring_warranties(self, days: int = 30) -> List[User]:
        """Find users with warranty alerts enabled who should be notified of expiring warranties."""
        pass
