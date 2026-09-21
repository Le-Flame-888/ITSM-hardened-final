"""
Update User Command
Command for updating an existing user.
"""

import uuid
from typing import Optional, Dict, Any
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class UpdateUserCommand(BaseCommand):
    """
    Command for updating an existing user.
    """
    
    def __init__(
        self,
        user_id: uuid.UUID,
        updated_by: uuid.UUID,
        updates: Dict[str, Any]
    ):
        super().__init__()
        self.user_id = user_id
        self.updated_by = updated_by
        self.updates = updates
    
    def validate(self) -> None:
        """Validate the update user command."""
        if not self.user_id:
            raise ValidationException("User ID is required", field='user_id')
        
        if not self.updated_by:
            raise ValidationException("Updated by user ID is required", field='updated_by')
        
        if not self.updates:
            raise ValidationException("Updates dictionary is required", field='updates')
