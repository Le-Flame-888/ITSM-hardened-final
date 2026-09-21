"""
Assign Asset Command
Command for assigning an asset to a user or organization.
"""

from typing import Optional
import uuid
from datetime import datetime
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class AssignAssetCommand(BaseCommand):
    """
    Command for assigning an asset to a user or organization.
    """
    
    def __init__(
        self,
        asset_id: uuid.UUID,
        assigned_to_id: uuid.UUID,
        assigned_to_type: str = 'user',
        assignment_type: str = 'permanent',
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        location_id: Optional[uuid.UUID] = None,
        purpose: Optional[str] = None,
        notes: Optional[str] = None,
        assigned_by_id: Optional[uuid.UUID] = None
    ):
        super().__init__()
        
        self.asset_id = asset_id
        self.assigned_to_id = assigned_to_id
        self.assigned_to_type = assigned_to_type
        self.assignment_type = assignment_type
        self.start_date = start_date
        self.end_date = end_date
        self.location_id = location_id
        self.purpose = purpose
        self.notes = notes
        self.assigned_by_id = assigned_by_id
    
    def validate(self) -> None:
        """Validate the command."""
        if not self.asset_id:
            raise ValidationException("Asset ID is required", field='asset_id')
        
        if not self.assigned_to_id:
            raise ValidationException("Assigned to ID is required", field='assigned_to_id')
        
        if self.assigned_to_type not in ['user', 'organization']:
            raise ValidationException(
                f"Invalid assigned_to_type: {self.assigned_to_type}",
                field='assigned_to_type'
            )
        
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationException("End date must be after start date", field='end_date')
