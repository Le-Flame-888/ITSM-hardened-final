"""
Event Type Value Object
Represents the type of asset event.
"""

from enum import Enum


class EventType(Enum):
    """Event type enumeration for asset lifecycle events."""
    CREATED = 'created'
    UPDATED = 'updated'
    ASSIGNED = 'assigned'
    TRANSFERRED = 'transferred'
    RETURNED = 'returned'
    MAINTENANCE_STARTED = 'maintenance_started'
    MAINTENANCE_COMPLETED = 'maintenance_completed'
    WARRANTY_EXPIRED = 'warranty_expired'
    LICENSE_EXPIRED = 'license_expired'
    RETIRED = 'retired'
    DELETED = 'deleted'
    STATUS_CHANGED = 'status_changed'
    LOCATION_CHANGED = 'location_changed'
    
    CHOICES = [
        (CREATED, 'Created'),
        (UPDATED, 'Updated'),
        (ASSIGNED, 'Assigned'),
        (TRANSFERRED, 'Transferred'),
        (RETURNED, 'Returned'),
        (MAINTENANCE_STARTED, 'Maintenance Started'),
        (MAINTENANCE_COMPLETED, 'Maintenance Completed'),
        (WARRANTY_EXPIRED, 'Warranty Expired'),
        (LICENSE_EXPIRED, 'License Expired'),
        (RETIRED, 'Retired'),
        (DELETED, 'Deleted'),
        (STATUS_CHANGED, 'Status Changed'),
        (LOCATION_CHANGED, 'Location Changed'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'EventType':
        """Create EventType from string."""
        for event_type in cls:
            if event_type.value == value:
                return event_type
        raise ValueError(f"Invalid event type: {value}")
    
    def is_lifecycle_event(self) -> bool:
        """Check if event is a lifecycle event (affects asset state)."""
        return self in [
            self.CREATED,
            self.ASSIGNED,
            self.TRANSFERRED,
            self.RETURNED,
            self.RETIRED,
            self.DELETED,
        ]
    
    def is_maintenance_event(self) -> bool:
        """Check if event is maintenance-related."""
        return self in [
            self.MAINTENANCE_STARTED,
            self.MAINTENANCE_COMPLETED,
        ]
    
    def is_expiration_event(self) -> bool:
        """Check if event is expiration-related."""
        return self in [
            self.WARRANTY_EXPIRED,
            self.LICENSE_EXPIRED,
        ]
