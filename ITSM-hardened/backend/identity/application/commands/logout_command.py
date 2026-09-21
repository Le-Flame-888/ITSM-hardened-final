"""
Logout Command
Command for user logout.
"""

import uuid
from typing import Optional
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class LogoutCommand(BaseCommand):
    """
    Command for user logout.
    """
    
    def __init__(self, user_id: uuid.UUID):
        super().__init__()
        self.user_id = user_id
    
    def validate(self) -> None:
        """Validate the logout command."""
        if not self.user_id:
            raise ValidationException("User ID is required", field='user_id')
