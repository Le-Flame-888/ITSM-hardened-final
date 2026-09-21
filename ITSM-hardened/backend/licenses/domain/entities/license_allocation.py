"""
License Allocation Entity
Represents the allocation of a license seat to an asset.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException


class LicenseAllocation(Entity):
    """
    Represents the allocation of a license seat to an asset.
    Tracks which assets are using which licenses and when.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        license_id: Optional[uuid.UUID] = None,
        asset_id: Optional[uuid.UUID] = None,
        allocated_at: Optional[datetime] = None,
        deallocated_at: Optional[datetime] = None,
        allocated_by_id: Optional[uuid.UUID] = None,
        deallocated_by_id: Optional[uuid.UUID] = None,
        notes: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.license_id = license_id
        self.asset_id = asset_id
        self.allocated_at = allocated_at or datetime.utcnow()
        self.deallocated_at = deallocated_at
        self.allocated_by_id = allocated_by_id
        self.deallocated_by_id = deallocated_by_id
        self.notes = notes
    
    def validate(self) -> None:
        """Validate license allocation data."""
        if not self.license_id:
            raise ValidationException("License ID is required", field='license_id')
        
        if not self.asset_id:
            raise ValidationException("Asset ID is required", field='asset_id')
        
        if self.allocated_at and self.deallocated_at:
            if self.allocated_at > self.deallocated_at:
                raise ValidationException(
                    "Deallocated date must be after allocated date",
                    field='deallocated_at'
                )
    
    def deallocate(self, deallocated_by_id: uuid.UUID, notes: Optional[str] = None) -> None:
        """Deallocate the license from the asset."""
        if self.deallocated_at:
            raise ValidationException("License allocation is already deallocated")
        
        self.deallocated_at = datetime.utcnow()
        self.deallocated_by_id = deallocated_by_id
        if notes:
            self.notes = f"{self.notes or ''}\n[Deallocated: {notes}]".strip()
        self.mark_as_updated()
    
    def is_active(self) -> bool:
        """Check if allocation is currently active."""
        return self.deallocated_at is None
    
    def get_allocation_duration_days(self) -> Optional[int]:
        """Get allocation duration in days."""
        if not self.allocated_at:
            return None
        
        end_date = self.deallocated_at or datetime.utcnow()
        return (end_date - self.allocated_at).days
    
    def to_dict(self) -> dict:
        """Convert license allocation to dictionary representation."""
        data = super().to_dict()
        data.update({
            'license_id': str(self.license_id) if self.license_id else None,
            'asset_id': str(self.asset_id) if self.asset_id else None,
            'allocated_at': self.allocated_at.isoformat() if self.allocated_at else None,
            'deallocated_at': self.deallocated_at.isoformat() if self.deallocated_at else None,
            'allocated_by_id': str(self.allocated_by_id) if self.allocated_by_id else None,
            'deallocated_by_id': str(self.deallocated_by_id) if self.deallocated_by_id else None,
            'notes': self.notes,
            'is_active': self.is_active(),
            'allocation_duration_days': self.get_allocation_duration_days(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the license allocation."""
        return f"LicenseAllocation(id={self._id}, license_id={self.license_id}, asset_id={self.asset_id})"
