"""
MFA Secret Value Object
Represents an MFA secret as a value object.
"""

import pyotp
from core.domain.value_objects import ValueObject
from core.domain.exceptions import ValidationException


class MFASecret(ValueObject):
    """
    MFA secret value object for TOTP-based authentication.
    """
    
    def __init__(self, secret: Optional[str] = None):
        self.secret = secret or pyotp.random_base32()
        self._validate()
    
    def _validate(self) -> None:
        """Validate MFA secret."""
        if not self.secret:
            raise ValidationException("MFA secret is required")
        
        if len(self.secret) != 32:
            raise ValidationException("MFA secret must be 32 characters long")
    
    def _get_values(self) -> dict:
        """Get MFA secret values (without the actual secret for security)."""
        return {'length': len(self.secret)}
    
    def verify_token(self, token: str) -> bool:
        """Verify a TOTP token against this secret."""
        totp = pyotp.TOTP(self.secret)
        return totp.verify(token, valid_window=1)
    
    def get_provisioning_uri(self, email: str, issuer: str = "SIGAI") -> str:
        """Get the provisioning URI for QR code generation."""
        totp = pyotp.TOTP(self.secret)
        return totp.provisioning_uri(email, issuer=issuer)
