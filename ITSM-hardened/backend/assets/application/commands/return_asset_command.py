"""
Return Asset Command
Command for returning an asset from assignment.
"""

from typing import Optional
import uuid
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class ReturnAssetCommand(BaseCommand):
    """
    Command for returning an asset from assignment.
    """
    
    def __init__(
        self,
        assignment_id: uuid.UUID,
        condition: Optional[str] = None,
        returned_by_id: Optional[uuid.UUID] = None
    ):
        super().__init__()
        
        self.assignment_id = assignment_id
        self.condition = condition
        self.returned_by_id = returned_by_id
    
    def validate(self) -> None:
        """Validate the command."""
        if not self.assignment_id:
            raise ValidationException("Assignment ID is required", field='assignment_id')
