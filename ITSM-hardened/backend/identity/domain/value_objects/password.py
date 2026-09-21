"""
Password Value Object
Represents a password with validation and hashing.
"""

import re
from typing import Optional
from core.domain.value_objects import ValueObject
from core.domain.exceptions import ValidationException


class Password(ValueObject):
    """
    Password value object with validation.
    Enforces strong password requirements.
    """
    
    MIN_LENGTH = 12
    
    def __init__(self, plain_password: str):
        self.plain_password = plain_password
        self._validate()
    
    def _validate(self) -> None:
        """Validate password strength."""
        if not self.plain_password:
            raise ValidationException("Password is required")
        
        if len(self.plain_password) < self.MIN_LENGTH:
            raise ValidationException(
                f"Password must be at least {self.MIN_LENGTH} characters long"
            )
        
        if not re.search(r'[A-Z]', self.plain_password):
            raise ValidationException("Password must contain at least one uppercase letter")
        
        if not re.search(r'[a-z]', self.plain_password):
            raise ValidationException("Password must contain at least one lowercase letter")
        
        if not re.search(r'\d', self.plain_password):
            raise ValidationException("Password must contain at least one digit")
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', self.plain_password):
            raise ValidationException("Password must contain at least one special character")
    
    def _get_values(self) -> dict:
        """Get password values (without the actual password for security)."""
        return {
            'length': len(self.plain_password),
            'has_uppercase': bool(re.search(r'[A-Z]', self.plain_password)),
            'has_lowercase': bool(re.search(r'[a-z]', self.plain_password)),
            'has_digit': bool(re.search(r'\d', self.plain_password)),
            'has_special': bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', self.plain_password)),
        }
