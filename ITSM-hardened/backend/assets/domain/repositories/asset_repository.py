"""
Asset Repository Interface
Defines the contract for asset data access operations.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from assets.domain.entities.asset import Asset


class AssetRepository(Repository[Asset]):
    """
    Repository interface for Asset entity.
    Defines the contract for asset data access operations.
    """
    
    def find_by_asset_tag(self, asset_tag: str) -> Optional[Asset]:
        """Find an asset by asset tag."""
        pass
    
    def find_by_type(self, asset_type: str) -> List[Asset]:
        """Find all assets of a specific type."""
        pass
    
    def find_by_status(self, status: str) -> List[Asset]:
        """Find all assets with a specific status."""
        pass
    
    def find_by_organization(
        self,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None,
        location_id: Optional[uuid.UUID] = None
    ) -> List[Asset]:
        """Find assets by organization hierarchy."""
        pass
    
    def find_by_category(self, category_id: uuid.UUID) -> List[Asset]:
        """Find all assets in a category."""
        pass
    
    def find_by_supplier(self, fournisseur_id: uuid.UUID) -> List[Asset]:
        """Find all assets from a specific supplier."""
        pass
    
    def find_expiring_warranties(self, days: int = 30) -> List[Asset]:
        """Find assets with warranties expiring within the specified days."""
        pass
    
    def find_expiring_licenses(self, days: int = 30) -> List[Asset]:
        """Find software assets with licenses expiring within the specified days."""
        pass
    
    def search(self, query: str) -> List[Asset]:
        """Search assets by designation, asset tag, or serial number."""
        pass
