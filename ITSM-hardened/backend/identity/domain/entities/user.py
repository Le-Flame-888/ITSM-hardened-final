"""
User Entity
Represents a user in the identity domain.
"""

import uuid
import pyotp
from typing import Optional, List
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException, BusinessRuleException


class User(Entity):
    """
    User entity representing a system user.
    Contains authentication, authorization, and profile information.
    """
    
    class Role:
        SUPER_ADMIN = 'super_admin'
        IT_ADMIN = 'it_admin'
        IT_OPERATOR = 'it_operator'
        SERVICE_MANAGER = 'service_manager'
        AUDITOR = 'auditor'
        EMPLOYEE = 'employee'
        
        CHOICES = [
            (SUPER_ADMIN, 'Super Administrateur'),
            (IT_ADMIN, 'Administrateur IT'),
            (IT_OPERATOR, 'Opérateur IT'),
            (SERVICE_MANAGER, 'Chef de service'),
            (AUDITOR, 'Auditeur'),
            (EMPLOYEE, 'Employé'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        email: str = '',
        nom: str = '',
        prenom: str = '',
        role: str = Role.EMPLOYEE,
        username: Optional[str] = None,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None,
        mfa_enabled: bool = False,
        mfa_secret: Optional[str] = None,
        mfa_backup_codes: Optional[List[str]] = None,
        email_notifications: bool = True,
        warranty_alerts: bool = True,
        licence_alerts: bool = True,
        audit_alerts: bool = False,
        is_active: bool = True,
        is_locked: bool = False,
        failed_login_attempts: int = 0,
        last_login: Optional[datetime] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.email = email
        self.nom = nom
        self.prenom = prenom
        self.role = role
        self.username = username
        self.ministry_id = ministry_id
        self.direction_id = direction_id
        self.service_id = service_id
        self.office_id = office_id
        
        # MFA configuration
        self.mfa_enabled = mfa_enabled
        self.mfa_secret = mfa_secret
        self.mfa_backup_codes = mfa_backup_codes or []
        
        # Notification preferences
        self.email_notifications = email_notifications
        self.warranty_alerts = warranty_alerts
        self.licence_alerts = licence_alerts
        self.audit_alerts = audit_alerts
        
        # Account status
        self.is_active = is_active
        self.is_locked = is_locked
        self.failed_login_attempts = failed_login_attempts
        self.last_login = last_login
    
    def validate(self) -> None:
        """Validate user data."""
        if not self.email:
            raise ValidationException("Email is required", field='email')
        
        if not self.nom:
            raise ValidationException("Nom is required", field='nom')
        
        if not self.prenom:
            raise ValidationException("Prénom is required", field='prenom')
        
        if self.role not in [r[0] for r in self.Role.CHOICES]:
            raise ValidationException(f"Invalid role: {self.role}", field='role')
    
    def enable_mfa(self) -> str:
        """Enable MFA for the user and return the secret."""
        self.mfa_secret = pyotp.random_base32()
        self.mfa_enabled = True
        self.mfa_backup_codes = self._generate_backup_codes()
        self.mark_as_updated()
        return self.mfa_secret
    
    def disable_mfa(self) -> None:
        """Disable MFA for the user."""
        self.mfa_enabled = False
        self.mfa_secret = None
        self.mfa_backup_codes = []
        self.mark_as_updated()
    
    def verify_mfa_token(self, token: str) -> bool:
        """Verify an MFA token."""
        if not self.mfa_enabled or not self.mfa_secret:
            return False
        
        totp = pyotp.TOTP(self.mfa_secret)
        return totp.verify(token, valid_window=1)
    
    def verify_backup_code(self, code: str) -> bool:
        """Verify a backup code and remove it if valid."""
        if code in self.mfa_backup_codes:
            self.mfa_backup_codes.remove(code)
            self.mark_as_updated()
            return True
        return False
    
    def _generate_backup_codes(self) -> List[str]:
        """Generate 10 backup codes for MFA."""
        import secrets
        return [secrets.token_hex(4).upper() for _ in range(10)]
    
    def record_failed_login(self) -> None:
        """Record a failed login attempt."""
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= 5:
            self.lock_account()
        self.mark_as_updated()
    
    def record_successful_login(self) -> None:
        """Record a successful login."""
        self.failed_login_attempts = 0
        self.last_login = datetime.utcnow()
        self.mark_as_updated()
    
    def lock_account(self) -> None:
        """Lock the user account."""
        self.is_locked = True
        self.mark_as_updated()
    
    def unlock_account(self) -> None:
        """Unlock the user account."""
        self.is_locked = False
        self.failed_login_attempts = 0
        self.mark_as_updated()
    
    def is_admin(self) -> bool:
        """Check if user has admin role."""
        return self.role in [self.Role.SUPER_ADMIN, self.Role.IT_ADMIN]
    
    def can_manage_users(self) -> bool:
        """Check if user can manage other users."""
        return self.role in [self.Role.SUPER_ADMIN, self.Role.IT_ADMIN]
    
    def can_view_audit(self) -> bool:
        """Check if user can view audit logs."""
        return self.role in [self.Role.SUPER_ADMIN, self.Role.AUDITOR]
    
    def get_full_name(self) -> str:
        """Get user's full name."""
        return f"{self.prenom} {self.nom}"
    
    def to_dict(self) -> dict:
        """Convert user to dictionary representation."""
        data = super().to_dict()
        data.update({
            'email': self.email,
            'nom': self.nom,
            'prenom': self.prenom,
            'role': self.role,
            'username': self.username,
            'ministry_id': str(self.ministry_id) if self.ministry_id else None,
            'direction_id': str(self.direction_id) if self.direction_id else None,
            'service_id': str(self.service_id) if self.service_id else None,
            'office_id': str(self.office_id) if self.office_id else None,
            'mfa_enabled': self.mfa_enabled,
            'email_notifications': self.email_notifications,
            'warranty_alerts': self.warranty_alerts,
            'licence_alerts': self.licence_alerts,
            'audit_alerts': self.audit_alerts,
            'is_active': self.is_active,
            'is_locked': self.is_locked,
            'failed_login_attempts': self.failed_login_attempts,
            'last_login': self.last_login.isoformat() if self.last_login else None,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the user."""
        return f"User(id={self._id}, email={self.email}, role={self.role})"
