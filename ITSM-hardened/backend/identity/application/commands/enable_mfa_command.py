"""
Enable MFA Command
Command for enabling MFA for a user.
"""

import uuid
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class EnableMFACommand(BaseCommand):
    """
    Command for enabling MFA for a user.
    """
    
    def __init__(self, user_id: uuid.UUID):
        super().__init__()
        self.user_id = user_id
    
    def validate(self) -> None:
        """Validate the enable MFA command."""
        if not self.user_id:
            raise ValidationException("User ID is required", field='user_id')
