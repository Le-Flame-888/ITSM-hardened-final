"""
QR Code Service
Domain service for generating, storing, and scanning QR codes for asset identification.
"""

import uuid
import qrcode
from io import BytesIO
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.exceptions import ValidationException


class QRCodeService:
    """
    Domain service for QR code generation and management.
    Handles QR code generation, storage, and asset lookup functionality.
    """
    
    def __init__(self, base_url: str = "https://itsm.ministere.ma/asset"):
        self.base_url = base_url
    
    def generate_qr_code(
        self,
        asset_id: uuid.UUID,
        asset_tag: Optional[str] = None,
        size: int = 300,
        error_correction: str = 'M'
    ) -> bytes:
        """
        Generate a QR code for an asset.
        
        Args:
            asset_id: The UUID of the asset
            asset_tag: Optional asset tag for display
            size: Size of the QR code in pixels
            error_correction: Error correction level (L, M, Q, H)
        
        Returns:
            QR code image as bytes
        """
        # Create asset URL
        asset_url = f"{self.base_url}/{asset_id}"
        
        # Map error correction levels
        error_correction_map = {
            'L': qrcode.constants.ERROR_CORRECT_L,
            'M': qrcode.constants.ERROR_CORRECT_M,
            'Q': qrcode.constants.ERROR_CORRECT_Q,
            'H': qrcode.constants.ERROR_CORRECT_H,
        }
        
        ec_level = error_correction_map.get(error_correction, qrcode.constants.ERROR_CORRECT_M)
        
        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=ec_level,
            box_size=10,
            border=4,
        )
        qr.add_data(asset_url)
        qr.make(fit=True)
        
        # Create QR code image
        qr_img = qr.make_image(fill_color="black", back_color="white")
        
        # Resize if needed
        if size != 300:
            qr_img = qr_img.resize((size, size))
        
        # Convert to bytes
        img_buffer = BytesIO()
        qr_img.save(img_buffer, format='PNG')
        img_bytes = img_buffer.getvalue()
        
        return img_bytes
    
    def generate_qr_code_with_metadata(
        self,
        asset_id: uuid.UUID,
        asset_data: Dict[str, Any],
        size: int = 300
    ) -> bytes:
        """
        Generate a QR code with embedded asset metadata.
        
        Args:
            asset_id: The UUID of the asset
            asset_data: Dictionary containing asset information
            size: Size of the QR code in pixels
        
        Returns:
            QR code image as bytes
        """
        # Create data payload with asset information
        payload = {
            'id': str(asset_id),
            'tag': asset_data.get('asset_tag'),
            'type': asset_data.get('asset_type'),
            'serial': asset_data.get('numero_serie'),
        }
        
        # Convert to JSON string
        import json
        payload_str = json.dumps(payload)
        
        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4,
        )
        qr.add_data(payload_str)
        qr.make(fit=True)
        
        qr_img = qr.make_image(fill_color="black", back_color="white")
        
        if size != 300:
            qr_img = qr_img.resize((size, size))
        
        img_buffer = BytesIO()
        qr_img.save(img_buffer, format='PNG')
        img_bytes = img_buffer.getvalue()
        
        return img_bytes
    
    def scan_qr_code(self, qr_data: str) -> Dict[str, Any]:
        """
        Parse QR code data and extract asset information.
        
        Args:
            qr_data: The data string from the QR code
        
        Returns:
            Dictionary containing asset information
        """
        import json
        
        # Try to parse as JSON (for metadata QR codes)
        try:
            data = json.loads(qr_data)
            return {
                'asset_id': data.get('id'),
                'asset_tag': data.get('tag'),
                'asset_type': data.get('type'),
                'serial_number': data.get('serial'),
                'scan_type': 'metadata'
            }
        except json.JSONDecodeError:
            pass
        
        # Try to parse as URL (for URL QR codes)
        if qr_data.startswith(self.base_url):
            asset_id = qr_data.split('/')[-1]
            try:
                uuid.UUID(asset_id)  # Validate UUID format
                return {
                    'asset_id': asset_id,
                    'scan_type': 'url'
                }
            except ValueError:
                pass
        
        # Return raw data if neither format matches
        return {
            'raw_data': qr_data,
            'scan_type': 'unknown'
        }
    
    def validate_qr_code_data(self, qr_data: str) -> bool:
        """
        Validate QR code data format.
        
        Args:
            qr_data: The data string from the QR code
        
        Returns:
            True if valid, False otherwise
        """
        result = self.scan_qr_code(qr_data)
        return result.get('scan_type') in ['metadata', 'url']
    
    def get_asset_lookup_url(self, asset_id: uuid.UUID) -> str:
        """
        Generate the lookup URL for an asset.
        
        Args:
            asset_id: The UUID of the asset
        
        Returns:
            URL string for asset lookup
        """
        return f"{self.base_url}/{asset_id}"
    
    def generate_qr_code_filename(self, asset_id: uuid.UUID, asset_tag: Optional[str] = None) -> str:
        """
        Generate a filename for storing the QR code image.
        
        Args:
            asset_id: The UUID of the asset
            asset_tag: Optional asset tag
        
        Returns:
            Filename string
        """
        if asset_tag:
            return f"qr_{asset_tag}_{asset_id}.png"
        return f"qr_{asset_id}.png"
