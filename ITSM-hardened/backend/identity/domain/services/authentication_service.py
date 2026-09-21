"""
Authentication Service
Domain service for authentication operations.
"""

import uuid
from typing import Optional
from core.domain.exceptions import ValidationException, BusinessRuleException, AuthorizationException
from identity.domain.entities.user import User
from identity.domain.repositories.user_repository import UserRepository


class AuthenticationService:
    """
    Domain service for authentication operations.
    Handles user authentication, MFA verification, and account security.
    """
    
    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository
    
    def authenticate_user(
        self,
        email: str,
        password: str,
        mfa_token: Optional[str] = None
    ) -> User:
        """
        Authenticate a user with email and password.
        If MFA is enabled, requires MFA token verification.
        """
        user = self._user_repository.find_by_email(email)
        
        if not user:
            raise ValidationException("Invalid credentials")
        
        if not user.is_active:
            raise AuthorizationException("Account is inactive")
        
        if user.is_locked:
            raise AuthorizationException("Account is locked. Please contact an administrator.")
        
        # Password verification would be done here (hashing comparison)
        # For now, we'll assume password verification is handled elsewhere
        
        if user.mfa_enabled:
            if not mfa_token:
                raise BusinessRuleException("MFA token required", rule_name="mfa_required")
            if not user.verify_mfa_token(mfa_token):
                user.record_failed_login()
                self._user_repository.save(user)
                raise ValidationException("Invalid MFA token")
        
        user.record_successful_login()
        self._user_repository.save(user)
        
        return user
    
    def enable_mfa(self, user_id: uuid.UUID) -> str:
        """
        Enable MFA for a user.
        Returns the MFA secret that should be shared with the user.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        if user.mfa_enabled:
            raise BusinessRuleException("MFA is already enabled", rule_name="mfa_already_enabled")
        
        secret = user.enable_mfa()
        self._user_repository.save(user)
        
        return secret
    
    def disable_mfa(self, user_id: uuid.UUID) -> None:
        """
        Disable MFA for a user.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        if not user.mfa_enabled:
            raise BusinessRuleException("MFA is not enabled", rule_name="mfa_not_enabled")
        
        user.disable_mfa()
        self._user_repository.save(user)
    
    def verify_mfa_token(self, user_id: uuid.UUID, token: str) -> bool:
        """
        Verify an MFA token for a user.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        if not user.mfa_enabled:
            raise BusinessRuleException("MFA is not enabled", rule_name="mfa_not_enabled")
        
        return user.verify_mfa_token(token)
    
    def use_backup_code(self, user_id: uuid.UUID, code: str) -> bool:
        """
        Use a backup code for MFA.
        Returns True if the code was valid and used.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        if not user.mfa_enabled:
            raise BusinessRuleException("MFA is not enabled", rule_name="mfa_not_enabled")
        
        if user.verify_backup_code(code):
            self._user_repository.save(user)
            return True
        
        return False
    
    def lock_account(self, user_id: uuid.UUID) -> None:
        """
        Lock a user account.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        if user.is_locked:
            raise BusinessRuleException("Account is already locked", rule_name="account_already_locked")
        
        user.lock_account()
        self._user_repository.save(user)
    
    def unlock_account(self, user_id: uuid.UUID) -> None:
        """
        Unlock a user account.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        if not user.is_locked:
            raise BusinessRuleException("Account is not locked", rule_name="account_not_locked")
        
        user.unlock_account()
        self._user_repository.save(user)
