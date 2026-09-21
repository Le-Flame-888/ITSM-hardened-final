"""
Excel Export Service
Domain service for exporting inventory data to Excel files.
"""

from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime
from ..entities.inventory_item import InventoryItem
from ..entities.inventory_sync import InventorySync
from ..repositories.inventory_repository import InventoryRepository
from ..repositories.inventory_sync_repository import InventorySyncRepository
from core.domain.exceptions import ValidationException


class ExcelExportService:
    """
    Domain service for exporting inventory data to Excel files.
    Handles filtering, formatting, and file generation.
    """
    
    def __init__(
        self,
        inventory_repository: InventoryRepository,
        sync_repository: InventorySyncRepository
    ):
        self.inventory_repository = inventory_repository
        self.sync_repository = sync_repository
    
    def export_to_excel(
        self,
        started_by_id: uuid.UUID,
        status_filter: Optional[str] = None,
        source_filter: Optional[str] = None,
        output_path: Optional[str] = None
    ) -> InventorySync:
        """
        Export inventory data to Excel file.
        """
        # Create sync operation
        sync = self.create_export_sync(started_by_id, output_path)
        
        try:
            # Get inventory items based on filters
            items = self._get_filtered_items(status_filter, source_filter)
            
            # Generate Excel file
            file_path = self._generate_excel_file(items, output_path)
            
            # Update sync with file path
            sync.file_path = file_path
            sync.items_processed = len(items)
            sync.items_successful = len(items)
            
            sync.complete()
            return self.sync_repository.save(sync)
        
        except Exception as e:
            sync.fail(str(e))
            return self.sync_repository.save(sync)
    
    def create_export_sync(
        self,
        started_by_id: uuid.UUID,
        output_path: Optional[str] = None
    ) -> InventorySync:
        """Create an export sync operation."""
        sync = InventorySync(
            sync_type=InventorySync.SyncType.EXCEL_EXPORT,
            started_by_id=started_by_id,
            file_path=output_path
        )
        sync.validate()
        sync.start()
        return self.sync_repository.save(sync)
    
    def _get_filtered_items(
        self,
        status_filter: Optional[str] = None,
        source_filter: Optional[str] = None
    ) -> List[InventoryItem]:
        """Get inventory items based on filters."""
        if status_filter:
            return self.inventory_repository.find_by_status(status_filter)
        
        if source_filter:
            # Would need to implement find_by_source in repository
            return self.inventory_repository.find_all()
        
        return self.inventory_repository.find_all()
    
    def _generate_excel_file(
        self,
        items: List[InventoryItem],
        output_path: Optional[str] = None
    ) -> str:
        """
        Generate Excel file from inventory items.
        This is a placeholder - actual implementation would use openpyxl or pandas.
        """
        # Placeholder implementation
        # In production, this would use:
        # import pandas as pd
        # data = [item.to_dict() for item in items]
        # df = pd.DataFrame(data)
        # file_path = output_path or f'inventory_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        # df.to_excel(file_path, index=False)
        # return file_path
        return output_path or 'inventory_export.xlsx'
    
    def get_export_columns(self) -> List[Dict[str, Any]]:
        """
        Get the column specification for Excel export.
        """
        return [
            {'key': 'asset_tag', 'label': 'Asset Tag', 'width': 15},
            {'key': 'serial_number', 'label': 'Serial Number', 'width': 25},
            {'key': 'mac_address', 'label': 'MAC Address', 'width': 18},
            {'key': 'ip_address', 'label': 'IP Address', 'width': 15},
            {'key': 'hostname', 'label': 'Hostname', 'width': 20},
            {'key': 'manufacturer', 'label': 'Manufacturer', 'width': 20},
            {'key': 'model', 'label': 'Model', 'width': 20},
            {'key': 'designation', 'label': 'Designation', 'width': 30},
            {'key': 'source', 'label': 'Source', 'width': 15},
            {'key': 'status', 'label': 'Status', 'width': 15},
            {'key': 'discovered_at', 'label': 'Discovered At', 'width': 20},
            {'key': 'validated_at', 'label': 'Validated At', 'width': 20},
            {'key': 'synced_at', 'label': 'Synced At', 'width': 20},
        ]
