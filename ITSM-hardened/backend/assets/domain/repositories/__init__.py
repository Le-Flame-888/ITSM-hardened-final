"""
Assets Domain Repository Interfaces
Defines repository interfaces for asset domain entities.
"""

from .asset_repository import AssetRepository
from .hardware_asset_repository import HardwareAssetRepository
from .software_asset_repository import SoftwareAssetRepository

__all__ = [
    'AssetRepository',
    'HardwareAssetRepository',
    'SoftwareAssetRepository',
]
