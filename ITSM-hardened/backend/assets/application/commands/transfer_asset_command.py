"""
Transfer Asset Command
Command for transferring an asset to another user or organization.
"""

from typing import Optional
import uuid
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class TransferAssetCommand(BaseCommand):
    """
    Command for transferring an asset to another user or organization.
    """
    
    def __init__(
        self,
        assignment_id: uuid.UUID,
        new_assigned_to_id: uuid.UUID,
        reason: Optional[str] = None,
        transferred_by_id: Optional[uuid.UUID] = None
    ):
        super().__init__()
        
        self.assignment_id = assignment_id
        self.new_assigned_to_id = new_assigned_to_id
        self.reason = reason
        self.transferred_by_id = transferred_by_id
    
    def validate(self) -> None:
        """Validate the command."""
        if not self.assignment_id:
            raise ValidationException("Assignment ID is required", field='assignment_id')
        
        if not self.new_assigned_to_id:
            raise ValidationException("New assigned to ID is required", field='new_assigned_to_id')
