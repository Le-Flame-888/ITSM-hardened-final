"""
Retire Asset Command
Command for retiring an asset.
"""

from typing import Optional
import uuid
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class RetireAssetCommand(BaseCommand):
    """
    Command for retiring an asset.
    """
    
    def __init__(
        self,
        asset_id: uuid.UUID,
        reason: Optional[str] = None,
        retired_by_id: Optional[uuid.UUID] = None
    ):
        super().__init__()
        
        self.asset_id = asset_id
        self.reason = reason
        self.retired_by_id = retired_by_id
    
    def validate(self) -> None:
        """Validate the command."""
        if not self.asset_id:
            raise ValidationException("Asset ID is required", field='asset_id')
