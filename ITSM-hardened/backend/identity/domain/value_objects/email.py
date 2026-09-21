"""
Email Value Object
Represents an email address as a value object.
"""

import re
from core.domain.value_objects import ValueObject
from core.domain.exceptions import ValidationException


class Email(ValueObject):
    """
    Email value object with validation.
    """
    
    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    
    def __init__(self, address: str):
        self.address = address.lower().strip()
        self._validate()
    
    def _validate(self) -> None:
        """Validate email address."""
        if not self.address:
            raise ValidationException("Email address is required")
        
        if not self.EMAIL_REGEX.match(self.address):
            raise ValidationException(f"Invalid email address: {self.address}")
    
    def _get_values(self) -> dict:
        """Get email values."""
        return {'address': self.address}
    
    def __str__(self) -> str:
        """String representation."""
        return self.address
