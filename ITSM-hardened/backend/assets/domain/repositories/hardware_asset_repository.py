"""
Hardware Asset Repository Interface
Defines the contract for hardware asset data access operations.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from assets.domain.entities.hardware_asset import HardwareAsset


class HardwareAssetRepository(Repository[HardwareAsset]):
    """
    Repository interface for HardwareAsset entity.
    Defines the contract for hardware asset data access operations.
    """
    
    def find_by_serial_number(self, numero_serie: str) -> Optional[HardwareAsset]:
        """Find a hardware asset by serial number."""
        pass
    
    def find_by_inventory_number(self, numero_inventaire: str) -> Optional[HardwareAsset]:
        """Find a hardware asset by inventory number."""
        pass
    
    def find_by_hardware_type(self, hardware_type: str) -> List[HardwareAsset]:
        """Find all hardware assets of a specific type."""
        pass
    
    def find_by_marque(self, marque: str) -> List[HardwareAsset]:
        """Find all hardware assets by brand."""
        pass
    
    def find_by_modele(self, modele: str) -> List[HardwareAsset]:
        """Find all hardware assets by model."""
        pass
    
    def find_with_valid_warranty(self) -> List[HardwareAsset]:
        """Find all hardware assets with valid warranties."""
        pass
    
    def find_with_expired_warranty(self) -> List[HardwareAsset]:
        """Find all hardware assets with expired warranties."""
        pass
