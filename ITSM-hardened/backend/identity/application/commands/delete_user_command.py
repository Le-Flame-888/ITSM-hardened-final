"""
Delete User Command
Command for deleting a user.
"""

import uuid
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class DeleteUserCommand(BaseCommand):
    """
    Command for deleting a user.
    """
    
    def __init__(self, user_id: uuid.UUID, deleted_by: uuid.UUID):
        super().__init__()
        self.user_id = user_id
        self.deleted_by = deleted_by
    
    def validate(self) -> None:
        """Validate the delete user command."""
        if not self.user_id:
            raise ValidationException("User ID is required", field='user_id')
        
        if not self.deleted_by:
            raise ValidationException("Deleted by user ID is required", field='deleted_by')
