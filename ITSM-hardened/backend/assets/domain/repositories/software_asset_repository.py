"""
Software Asset Repository Interface
Defines the contract for software asset data access operations.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from assets.domain.entities.software_asset import SoftwareAsset


class SoftwareAssetRepository(Repository[SoftwareAsset]):
    """
    Repository interface for SoftwareAsset entity.
    Defines the contract for software asset data access operations.
    """
    
    def find_by_software_name(self, nom_logiciel: str) -> List[SoftwareAsset]:
        """Find all software assets by software name."""
        pass
    
    def find_by_editor(self, editeur: str) -> List[SoftwareAsset]:
        """Find all software assets by editor/publisher."""
        pass
    
    def find_by_version(self, version: str) -> List[SoftwareAsset]:
        """Find all software assets by version."""
        pass
    
    def find_by_plateforme(self, plateforme: str) -> List[SoftwareAsset]:
        """Find all software assets by platform."""
        pass
    
    def find_with_valid_license(self) -> List[SoftwareAsset]:
        """Find all software assets with valid licenses."""
        pass
    
    def find_with_expired_license(self) -> List[SoftwareAsset]:
        """Find all software assets with expired licenses."""
        pass
    
    def find_perpetual_licenses(self) -> List[SoftwareAsset]:
        """Find all software assets with perpetual licenses."""
        pass
