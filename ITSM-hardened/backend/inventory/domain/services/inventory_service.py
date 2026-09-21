"""
Inventory Service
Domain service for inventory management operations.
"""

from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from ..entities.inventory_item import InventoryItem
from ..entities.inventory_sync import InventorySync
from ..repositories.inventory_repository import InventoryRepository
from ..repositories.inventory_sync_repository import InventorySyncRepository
from core.domain.exceptions import ValidationException


class InventoryService:
    """
    Domain service for inventory management operations.
    Handles business logic for inventory discovery, validation, and synchronization.
    """
    
    def __init__(
        self,
        inventory_repository: InventoryRepository,
        sync_repository: InventorySyncRepository
    ):
        self.inventory_repository = inventory_repository
        self.sync_repository = sync_repository
    
    def discover_asset(
        self,
        serial_number: Optional[str] = None,
        mac_address: Optional[str] = None,
        source: str = InventoryItem.Source.MANUAL,
        raw_data: Optional[Dict[str, Any]] = None
    ) -> InventoryItem:
        """
        Discover a new asset in inventory.
        """
        if not serial_number and not mac_address:
            raise ValidationException(
                "At least one of serial_number or mac_address is required"
            )
        
        # Check if already exists
        if serial_number:
            existing = self.inventory_repository.find_by_serial_number(serial_number)
            if existing:
                return existing
        
        if mac_address:
            existing = self.inventory_repository.find_by_mac_address(mac_address)
            if existing:
                return existing
        
        inventory_item = InventoryItem(
            serial_number=serial_number,
            mac_address=mac_address,
            source=source,
            raw_data=raw_data
        )
        inventory_item.validate()
        inventory_item.mark_as_discovered()
        
        return self.inventory_repository.save(inventory_item)
    
    def validate_inventory_item(self, item_id: uuid.UUID) -> InventoryItem:
        """
        Validate an inventory item.
        """
        item = self.inventory_repository.find_by_id(item_id)
        if not item:
            raise ValidationException(f"Inventory item not found: {item_id}")
        
        # Perform validation logic
        validation_errors = []
        
        if not item.serial_number:
            validation_errors.append("Serial number is required for sync")
        
        if not item.manufacturer:
            validation_errors.append("Manufacturer is recommended")
        
        if not item.model:
            validation_errors.append("Model is recommended")
        
        item.mark_as_validated(validation_errors if validation_errors else None)
        return self.inventory_repository.save(item)
    
    def sync_inventory_item(self, item_id: uuid.UUID, asset_id: uuid.UUID) -> InventoryItem:
        """
        Sync an inventory item with an asset.
        """
        item = self.inventory_repository.find_by_id(item_id)
        if not item:
            raise ValidationException(f"Inventory item not found: {item_id}")
        
        if not item.can_be_synced():
            raise ValidationException(
                f"Item cannot be synced. Current status: {item.status}"
            )
        
        item.mark_as_synced(asset_id)
        return self.inventory_repository.save(item)
    
    def create_sync_operation(
        self,
        sync_type: str,
        started_by_id: uuid.UUID,
        file_path: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> InventorySync:
        """
        Create a new inventory sync operation.
        """
        sync = InventorySync(
            sync_type=sync_type,
            started_by_id=started_by_id,
            file_path=file_path,
            metadata=metadata
        )
        sync.validate()
        sync.start()
        
        return self.sync_repository.save(sync)
    
    def complete_sync_operation(self, sync_id: uuid.UUID) -> InventorySync:
        """
        Complete a sync operation.
        """
        sync = self.sync_repository.find_by_id(sync_id)
        if not sync:
            raise ValidationException(f"Sync operation not found: {sync_id}")
        
        sync.complete()
        return self.sync_repository.save(sync)
    
    def fail_sync_operation(self, sync_id: uuid.UUID, error_message: str) -> InventorySync:
        """
        Fail a sync operation.
        """
        sync = self.sync_repository.find_by_id(sync_id)
        if not sync:
            raise ValidationException(f"Sync operation not found: {sync_id}")
        
        sync.fail(error_message)
        return self.sync_repository.save(sync)
    
    def get_pending_validation_items(self) -> List[InventoryItem]:
        """
        Get all inventory items pending validation.
        """
        return self.inventory_repository.find_pending_validation()
    
    def get_inventory_statistics(self) -> Dict[str, Any]:
        """
        Get inventory statistics.
        """
        total = self.inventory_repository.count()
        pending = self.inventory_repository.count_by_status(InventoryItem.InventoryStatus.PENDING.value)
        discovered = self.inventory_repository.count_by_status(InventoryItem.InventoryStatus.DISCOVERED.value)
        validated = self.inventory_repository.count_by_status(InventoryItem.InventoryStatus.VALIDATED.value)
        synced = self.inventory_repository.count_by_status(InventoryItem.InventoryStatus.SYNCED.value)
        errors = self.inventory_repository.count_by_status(InventoryItem.InventoryStatus.ERROR.value)
        
        return {
            'total': total,
            'pending': pending,
            'discovered': discovered,
            'validated': validated,
            'synced': synced,
            'errors': errors,
            'sync_rate': (synced / total * 100) if total > 0 else 0
        }
