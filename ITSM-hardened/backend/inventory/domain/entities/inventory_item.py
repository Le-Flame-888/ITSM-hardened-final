"""
Inventory Item Entity
Represents an item discovered during inventory operations.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException
from ..value_objects.inventory_status import InventoryStatus


class InventoryItem(AggregateRoot):
    """
    Represents an item discovered during inventory operations.
    Used for asset discovery, synchronization, and validation.
    """
    
    class Source:
        MANUAL = 'manual'
        NETWORK_SCAN = 'network_scan'
        EXCEL_IMPORT = 'excel_import'
        API_SYNC = 'api_sync'
        
        CHOICES = [
            (MANUAL, 'Manual Entry'),
            (NETWORK_SCAN, 'Network Scan'),
            (EXCEL_IMPORT, 'Excel Import'),
            (API_SYNC, 'API Sync'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        asset_tag: Optional[str] = None,
        serial_number: Optional[str] = None,
        mac_address: Optional[str] = None,
        ip_address: Optional[str] = None,
        hostname: Optional[str] = None,
        manufacturer: Optional[str] = None,
        model: Optional[str] = None,
        source: str = Source.MANUAL,
        status: str = InventoryStatus.PENDING.value,
        discovered_at: Optional[datetime] = None,
        validated_at: Optional[datetime] = None,
        synced_at: Optional[datetime] = None,
        raw_data: Optional[Dict[str, Any]] = None,
        validation_errors: Optional[list] = None,
        matched_asset_id: Optional[uuid.UUID] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.asset_tag = asset_tag
        self.serial_number = serial_number
        self.mac_address = mac_address
        self.ip_address = ip_address
        self.hostname = hostname
        self.manufacturer = manufacturer
        self.model = model
        self.source = source
        self.status = status
        self.discovered_at = discovered_at or datetime.utcnow()
        self.validated_at = validated_at
        self.synced_at = synced_at
        self.raw_data = raw_data or {}
        self.validation_errors = validation_errors or []
        self.matched_asset_id = matched_asset_id
    
    def validate(self) -> None:
        """Validate inventory item data."""
        if not self.serial_number and not self.mac_address:
            raise ValidationException(
                "At least one of serial_number or mac_address is required",
                field='identification'
            )
        
        if self.source not in [s[0] for s in self.Source.CHOICES]:
            raise ValidationException(f"Invalid source: {self.source}", field='source')
        
        try:
            InventoryStatus.from_string(self.status)
        except ValueError:
            raise ValidationException(f"Invalid status: {self.status}", field='status')
    
    def mark_as_discovered(self) -> None:
        """Mark item as discovered."""
        self.status = InventoryStatus.DISCOVERED.value
        self.discovered_at = datetime.utcnow()
        self.mark_as_updated()
    
    def mark_as_validated(self, errors: Optional[list] = None) -> None:
        """Mark item as validated."""
        if errors:
            self.status = InventoryStatus.ERROR.value
            self.validation_errors = errors
        else:
            self.status = InventoryStatus.VALIDATED.value
            self.validated_at = datetime.utcnow()
        self.mark_as_updated()
    
    def mark_as_synced(self, asset_id: uuid.UUID) -> None:
        """Mark item as synced with an asset."""
        self.status = InventoryStatus.SYNCED.value
        self.matched_asset_id = asset_id
        self.synced_at = datetime.utcnow()
        self.mark_as_updated()
    
    def can_be_synced(self) -> bool:
        """Check if item can be synced."""
        return self.status == InventoryStatus.VALIDATED.value
    
    def has_validation_errors(self) -> bool:
        """Check if item has validation errors."""
        return len(self.validation_errors) > 0
    
    def to_dict(self) -> dict:
        """Convert inventory item to dictionary representation."""
        data = super().to_dict()
        data.update({
            'asset_tag': self.asset_tag,
            'serial_number': self.serial_number,
            'mac_address': self.mac_address,
            'ip_address': self.ip_address,
            'hostname': self.hostname,
            'manufacturer': self.manufacturer,
            'model': self.model,
            'source': self.source,
            'status': self.status,
            'discovered_at': self.discovered_at.isoformat() if self.discovered_at else None,
            'validated_at': self.validated_at.isoformat() if self.validated_at else None,
            'synced_at': self.synced_at.isoformat() if self.synced_at else None,
            'raw_data': self.raw_data,
            'validation_errors': self.validation_errors,
            'matched_asset_id': str(self.matched_asset_id) if self.matched_asset_id else None,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the inventory item."""
        return f"InventoryItem(id={self._id}, serial={self.serial_number}, status={self.status})"
