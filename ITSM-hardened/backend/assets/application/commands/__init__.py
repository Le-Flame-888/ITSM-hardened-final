"""
Asset Commands
Command objects for asset-related operations following CQRS pattern.
"""

from .create_asset_command import CreateAssetCommand
from .update_asset_command import UpdateAssetCommand
from .assign_asset_command import AssignAssetCommand
from .transfer_asset_command import TransferAssetCommand
from .return_asset_command import ReturnAssetCommand
from .retire_asset_command import RetireAssetCommand

__all__ = [
    'CreateAssetCommand',
    'UpdateAssetCommand',
    'AssignAssetCommand',
    'TransferAssetCommand',
    'ReturnAssetCommand',
    'RetireAssetCommand',
]
