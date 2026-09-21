"""
Login Command
Command for user authentication.
"""

import uuid
from typing import Optional
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class LoginCommand(BaseCommand):
    """
    Command for user login.
    """
    
    def __init__(
        self,
        email: str,
        password: str,
        mfa_token: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        super().__init__()
        self.email = email
        self.password = password
        self.mfa_token = mfa_token
        self.ip_address = ip_address
        self.user_agent = user_agent
    
    def validate(self) -> None:
        """Validate the login command."""
        if not self.email:
            raise ValidationException("Email is required", field='email')
        
        if not self.password:
            raise ValidationException("Password is required", field='password')
