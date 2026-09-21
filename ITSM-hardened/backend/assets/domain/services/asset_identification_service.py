"""
Asset Identification Service
Domain service for asset identification and tagging.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.exceptions import ValidationException
from assets.domain.entities.asset import Asset
from assets.domain.repositories.asset_repository import AssetRepository
from assets.domain.services.qr_code_service import QRCodeService


class AssetIdentificationService:
    """
    Domain service for asset identification.
    Handles asset tag generation, QR code management, and asset lookup.
    """
    
    def __init__(
        self,
        asset_repository: AssetRepository,
        qr_code_service: QRCodeService
    ):
        self.asset_repository = asset_repository
        self.qr_code_service = qr_code_service
    
    def generate_asset_tag(
        self,
        asset_type: str,
        category_code: Optional[str] = None
    ) -> str:
        """
        Generate a unique asset tag.
        
        Format: [TYPE]-[CATEGORY]-[SEQUENCE]
        Example: HW-PC-0001
        """
        # Get type code
        type_codes = {
            'hardware': 'HW',
            'software': 'SW',
            'virtual_machine': 'VM',
            'ssl_certificate': 'SC',
            'cloud_resource': 'CR',
            'subscription': 'SB',
        }
        
        type_code = type_codes.get(asset_type, 'AS')
        category_code = category_code or 'GEN'
        
        # Get next sequence number (simplified - in production would use database sequence)
        sequence = self._get_next_sequence_number()
        
        return f"{type_code}-{category_code}-{sequence:04d}"
    
    def _get_next_sequence_number(self) -> int:
        """Get the next sequence number for asset tags."""
        # Placeholder implementation
        # In production, this would query a database sequence
        return 1
    
    def assign_asset_tag(self, asset_id: uuid.UUID, asset_tag: Optional[str] = None) -> str:
        """
        Assign a tag to an asset.
        
        Args:
            asset_id: The UUID of the asset
            asset_tag: Optional custom tag (auto-generated if not provided)
        
        Returns:
            The assigned asset tag
        """
        asset = self.asset_repository.find_by_id(asset_id)
        if not asset:
            raise ValidationException(f"Asset not found: {asset_id}")
        
        if asset_tag:
            # Validate custom tag format
            if not self._validate_asset_tag_format(asset_tag):
                raise ValidationException(f"Invalid asset tag format: {asset_tag}")
            
            # Check for duplicates
            existing = self.asset_repository.find_by_asset_tag(asset_tag)
            if existing and existing.id != asset_id:
                raise ValidationException(f"Asset tag already exists: {asset_tag}")
        else:
            # Auto-generate tag
            asset_tag = self.generate_asset_tag(asset.asset_type)
        
        # Update asset with tag
        asset.asset_tag = asset_tag
        asset.mark_as_updated()
        
        saved_asset = self.asset_repository.save(asset)
        
        return saved_asset.asset_tag
    
    def generate_and_store_qr_code(
        self,
        asset_id: uuid.UUID,
        size: int = 300
    ) -> Dict[str, Any]:
        """
        Generate and store QR code for an asset.
        
        Args:
            asset_id: The UUID of the asset
            size: Size of the QR code in pixels
        
        Returns:
            Dictionary containing QR code data and filename
        """
        asset = self.asset_repository.find_by_id(asset_id)
        if not asset:
            raise ValidationException(f"Asset not found: {asset_id}")
        
        # Ensure asset has a tag
        if not asset.asset_tag:
            self.assign_asset_tag(asset_id)
            asset = self.asset_repository.find_by_id(asset_id)
        
        # Generate QR code
        qr_bytes = self.qr_code_service.generate_qr_code(
            asset_id=asset_id,
            asset_tag=asset.asset_tag,
            size=size
        )
        
        # Generate filename
        filename = self.qr_code_service.generate_qr_code_filename(
            asset_id,
            asset.asset_tag
        )
        
        return {
            'qr_code_bytes': qr_bytes,
            'filename': filename,
            'asset_tag': asset.asset_tag,
            'lookup_url': self.qr_code_service.get_asset_lookup_url(asset_id)
        }
    
    def lookup_asset_by_qr(self, qr_data: str) -> Optional[Dict[str, Any]]:
        """
        Lookup an asset by scanning its QR code.
        
        Args:
            qr_data: The data string from the QR code
        
        Returns:
            Dictionary containing asset information or None if not found
        """
        # Parse QR code data
        parsed_data = self.qr_code_service.scan_qr_code(qr_data)
        
        asset_id_str = parsed_data.get('asset_id')
        if not asset_id_str:
            return None
        
        try:
            asset_id = uuid.UUID(asset_id_str)
        except ValueError:
            return None
        
        # Lookup asset
        asset = self.asset_repository.find_by_id(asset_id)
        if not asset:
            return None
        
        return asset.to_dict()
    
    def _validate_asset_tag_format(self, asset_tag: str) -> bool:
        """
        Validate asset tag format.
        
        Expected format: XXX-XXX-XXXX (e.g., HW-PC-0001)
        """
        parts = asset_tag.split('-')
        if len(parts) != 3:
            return False
        
        # Validate each part
        if len(parts[0]) != 2 or not parts[0].isalpha():
            return False
        
        if len(parts[1]) != 3 or not parts[1].isalnum():
            return False
        
        if len(parts[2]) != 4 or not parts[2].isdigit():
            return False
        
        return True
    
    def get_asset_identification_summary(self, asset_id: uuid.UUID) -> Dict[str, Any]:
        """
        Get identification summary for an asset.
        
        Args:
            asset_id: The UUID of the asset
        
        Returns:
            Dictionary containing identification information
        """
        asset = self.asset_repository.find_by_id(asset_id)
        if not asset:
            raise ValidationException(f"Asset not found: {asset_id}")
        
        return {
            'asset_id': str(asset.id),
            'asset_tag': asset.asset_tag,
            'serial_number': getattr(asset, 'numero_serie', None),
            'lookup_url': self.qr_code_service.get_asset_lookup_url(asset_id),
            'has_qr_code': bool(asset.asset_tag),
            'identification_complete': bool(asset.asset_tag and getattr(asset, 'numero_serie', None))
        }
