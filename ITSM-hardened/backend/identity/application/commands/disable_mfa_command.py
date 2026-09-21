"""
Disable MFA Command
Command for disabling MFA for a user.
"""

import uuid
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class DisableMFACommand(BaseCommand):
    """
    Command for disabling MFA for a user.
    """
    
    def __init__(self, user_id: uuid.UUID):
        super().__init__()
        self.user_id = user_id
    
    def validate(self) -> None:
        """Validate the disable MFA command."""
        if not self.user_id:
            raise ValidationException("User ID is required", field='user_id')
