"""
Event Store Models
Contains AssetEvent and AssetTimeline models for event-driven architecture.
"""

import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone


class AssetEvent(models.Model):
    """
    Domain event for asset lifecycle tracking.
    Records all important business events for assets.
    """
    
    class EventType(models.TextChoices):
        CREATED = 'created', 'Asset Created'
        UPDATED = 'updated', 'Asset Updated'
        ASSIGNED = 'assigned', 'Asset Assigned'
        TRANSFERRED = 'transferred', 'Asset Transferred'
        RETURNED = 'returned', 'Asset Returned'
        MAINTENANCE_STARTED = 'maintenance_started', 'Maintenance Started'
        MAINTENANCE_COMPLETED = 'maintenance_completed', 'Maintenance Completed'
        WARRANTY_EXPIRED = 'warranty_expired', 'Warranty Expired'
        LICENSE_EXPIRED = 'license_expired', 'License Expired'
        RETIRED = 'retired', 'Asset Retired'
        DELETED = 'deleted', 'Asset Deleted'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    asset_id = models.UUIDField(db_comment="ID of the asset that generated this event")
    event_type = models.CharField(max_length=50, choices=EventType.choices, db_comment="Type of event")
    event_data = models.JSONField(default=dict, db_comment="Event-specific data")
    occurred_at = models.DateTimeField(auto_now_add=True, db_comment="When the event occurred")
    caused_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='asset_events',
        db_comment="User who caused this event"
    )
    correlation_id = models.CharField(max_length=100, blank=True, null=True, db_comment="Correlation ID for linking related events")
    
    class Meta:
        verbose_name = "Asset Event"
        verbose_name_plural = "Asset Events"
        ordering = ['-occurred_at']
        indexes = [
            models.Index(fields=['asset_id']),
            models.Index(fields=['event_type']),
            models.Index(fields=['occurred_at']),
            models.Index(fields=['correlation_id']),
        ]
    
    def __str__(self):
        return f"{self.get_event_type_display()} - {self.asset_id}"
    
    def to_dict(self):
        """Convert event to dictionary representation."""
        return {
            'id': str(self.id),
            'asset_id': str(self.asset_id),
            'event_type': self.event_type,
            'event_type_display': self.get_event_type_display(),
            'event_data': self.event_data,
            'occurred_at': self.occurred_at.isoformat(),
            'caused_by': str(self.caused_by_id) if self.caused_by else None,
            'correlation_id': self.correlation_id,
        }


class AssetTimeline(models.Model):
    """
    Timeline view for assets, built from events.
    Provides a denormalized view of asset state over time.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    asset_id = models.UUIDField(unique=True, db_comment="ID of the asset")
    current_state = models.JSONField(default=dict, db_comment="Current state derived from events")
    last_event_id = models.UUIDField(db_comment="ID of the last event")
    last_event_type = models.CharField(max_length=50, db_comment="Type of the last event")
    last_event_at = models.DateTimeField(db_comment="When the last event occurred")
    total_events = models.PositiveIntegerField(default=0, db_comment="Total number of events for this asset")
    updated_at = models.DateTimeField(auto_now=True, db_comment="When the timeline was last updated")
    
    class Meta:
        verbose_name = "Asset Timeline"
        verbose_name_plural = "Asset Timelines"
        ordering = ['-last_event_at']
        indexes = [
            models.Index(fields=['asset_id']),
            models.Index(fields=['last_event_type']),
            models.Index(fields=['last_event_at']),
        ]
    
    def __str__(self):
        return f"Timeline for {self.asset_id}"
    
    def to_dict(self):
        """Convert timeline to dictionary representation."""
        return {
            'id': str(self.id),
            'asset_id': str(self.asset_id),
            'current_state': self.current_state,
            'last_event_id': str(self.last_event_id) if self.last_event_id else None,
            'last_event_type': self.last_event_type,
            'last_event_at': self.last_event_at.isoformat() if self.last_event_at else None,
            'total_events': self.total_events,
            'updated_at': self.updated_at.isoformat(),
        }
