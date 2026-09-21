"""
Inventory Sync Entity
Represents a synchronization operation for inventory data.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException


class InventorySync(AggregateRoot):
    """
    Represents a synchronization operation for inventory data.
    Tracks batch operations like Excel imports, network scans, or API syncs.
    """
    
    class SyncType:
        EXCEL_IMPORT = 'excel_import'
        EXCEL_EXPORT = 'excel_export'
        NETWORK_SCAN = 'network_scan'
        API_SYNC = 'api_sync'
        MANUAL_ENTRY = 'manual_entry'
        
        CHOICES = [
            (EXCEL_IMPORT, 'Excel Import'),
            (EXCEL_EXPORT, 'Excel Export'),
            (NETWORK_SCAN, 'Network Scan'),
            (API_SYNC, 'API Sync'),
            (MANUAL_ENTRY, 'Manual Entry'),
        ]
    
    class SyncStatus:
        PENDING = 'pending'
        IN_PROGRESS = 'in_progress'
        COMPLETED = 'completed'
        FAILED = 'failed'
        CANCELLED = 'cancelled'
        
        CHOICES = [
            (PENDING, 'Pending'),
            (IN_PROGRESS, 'In Progress'),
            (COMPLETED, 'Completed'),
            (FAILED, 'Failed'),
            (CANCELLED, 'Cancelled'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        sync_type: str = SyncType.EXCEL_IMPORT,
        status: str = SyncStatus.PENDING.value,
        started_by_id: Optional[uuid.UUID] = None,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        items_processed: int = 0,
        items_successful: int = 0,
        items_failed: int = 0,
        error_message: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        file_path: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.sync_type = sync_type
        self.status = status
        self.started_by_id = started_by_id
        self.started_at = started_at
        self.completed_at = completed_at
        self.items_processed = items_processed
        self.items_successful = items_successful
        self.items_failed = items_failed
        self.error_message = error_message
        self.metadata = metadata or {}
        self.file_path = file_path
    
    def validate(self) -> None:
        """Validate inventory sync data."""
        if self.sync_type not in [s[0] for s in self.SyncType.CHOICES]:
            raise ValidationException(f"Invalid sync type: {self.sync_type}", field='sync_type')
        
        valid_statuses = [s[0] for s in self.SyncStatus.CHOICES]
        if self.status not in valid_statuses:
            raise ValidationException(f"Invalid status: {self.status}", field='status')
        
        if self.items_processed < 0:
            raise ValidationException("Items processed cannot be negative", field='items_processed')
        
        if self.items_successful < 0:
            raise ValidationException("Items successful cannot be negative", field='items_successful')
        
        if self.items_failed < 0:
            raise ValidationException("Items failed cannot be negative", field='items_failed')
    
    def start(self) -> None:
        """Start the sync operation."""
        self.status = self.SyncStatus.IN_PROGRESS.value
        self.started_at = datetime.utcnow()
        self.mark_as_updated()
    
    def complete(self) -> None:
        """Mark the sync as completed."""
        self.status = self.SyncStatus.COMPLETED.value
        self.completed_at = datetime.utcnow()
        self.mark_as_updated()
    
    def fail(self, error_message: str) -> None:
        """Mark the sync as failed."""
        self.status = self.SyncStatus.FAILED.value
        self.error_message = error_message
        self.completed_at = datetime.utcnow()
        self.mark_as_updated()
    
    def cancel(self) -> None:
        """Cancel the sync operation."""
        self.status = self.SyncStatus.CANCELLED.value
        self.completed_at = datetime.utcnow()
        self.mark_as_updated()
    
    def increment_processed(self) -> None:
        """Increment the processed counter."""
        self.items_processed += 1
        self.mark_as_updated()
    
    def increment_successful(self) -> None:
        """Increment the successful counter."""
        self.items_successful += 1
        self.mark_as_updated()
    
    def increment_failed(self) -> None:
        """Increment the failed counter."""
        self.items_failed += 1
        self.mark_as_updated()
    
    def get_success_rate(self) -> float:
        """Calculate success rate as percentage."""
        if self.items_processed == 0:
            return 0.0
        return (self.items_successful / self.items_processed) * 100
    
    def is_completed(self) -> bool:
        """Check if sync is completed."""
        return self.status in [
            self.SyncStatus.COMPLETED.value,
            self.SyncStatus.FAILED.value,
            self.SyncStatus.CANCELLED.value
        ]
    
    def to_dict(self) -> dict:
        """Convert inventory sync to dictionary representation."""
        data = super().to_dict()
        data.update({
            'sync_type': self.sync_type,
            'status': self.status,
            'started_by_id': str(self.started_by_id) if self.started_by_id else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'items_processed': self.items_processed,
            'items_successful': self.items_successful,
            'items_failed': self.items_failed,
            'error_message': self.error_message,
            'metadata': self.metadata,
            'file_path': self.file_path,
            'success_rate': self.get_success_rate(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the inventory sync."""
        return f"InventorySync(id={self._id}, type={self.sync_type}, status={self.status})"
