"""
Event Service
Domain service for event-driven architecture.
"""

from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from ..entities.asset_event import AssetEvent
from ..entities.asset_timeline import AssetTimeline
from ..repositories.asset_event_repository import AssetEventRepository
from ..repositories.asset_timeline_repository import AssetTimelineRepository
from ..value_objects.event_type import EventType
from ..value_objects.event_severity import EventSeverity
from core.domain.exceptions import ValidationException


class EventService:
    """
    Domain service for event-driven architecture.
    Handles business logic for creating, storing, and managing
    asset events and timelines.
    """
    
    def __init__(
        self,
        event_repository: AssetEventRepository,
        timeline_repository: AssetTimelineRepository
    ):
        self.event_repository = event_repository
        self.timeline_repository = timeline_repository
    
    def create_event(
        self,
        asset_id: uuid.UUID,
        event_type: str,
        title: str,
        severity: str = EventSeverity.INFO.value,
        description: Optional[str] = None,
        event_data: Optional[Dict[str, Any]] = None,
        user_id: Optional[uuid.UUID] = None,
        correlation_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> AssetEvent:
        """
        Create a new asset event.
        """
        event = AssetEvent(
            asset_id=asset_id,
            event_type=event_type,
            severity=severity,
            title=title,
            description=description,
            event_data=event_data,
            user_id=user_id,
            correlation_id=correlation_id,
            metadata=metadata
        )
        event.validate()
        
        saved_event = self.event_repository.save(event)
        
        # Update timeline
        self._update_timeline(asset_id, saved_event.id)
        
        return saved_event
    
    def create_lifecycle_event(
        self,
        asset_id: uuid.UUID,
        event_type: str,
        title: str,
        user_id: Optional[uuid.UUID] = None,
        description: Optional[str] = None,
        event_data: Optional[Dict[str, Any]] = None
    ) -> AssetEvent:
        """
        Create a lifecycle event (higher severity by default).
        """
        return self.create_event(
            asset_id=asset_id,
            event_type=event_type,
            title=title,
            severity=EventSeverity.MEDIUM.value,
            description=description,
            event_data=event_data,
            user_id=user_id
        )
    
    def create_critical_event(
        self,
        asset_id: uuid.UUID,
        event_type: str,
        title: str,
        description: Optional[str] = None,
        event_data: Optional[Dict[str, Any]] = None,
        user_id: Optional[uuid.UUID] = None
    ) -> AssetEvent:
        """
        Create a critical event.
        """
        return self.create_event(
            asset_id=asset_id,
            event_type=event_type,
            title=title,
            severity=EventSeverity.CRITICAL.value,
            description=description,
            event_data=event_data,
            user_id=user_id
        )
    
    def get_asset_events(self, asset_id: uuid.UUID) -> List[AssetEvent]:
        """
        Get all events for an asset.
        """
        return self.event_repository.find_by_asset_id_ordered(asset_id)
    
    def get_asset_timeline(self, asset_id: uuid.UUID) -> Optional[AssetTimeline]:
        """
        Get the timeline for an asset.
        """
        return self.timeline_repository.find_by_asset_id(asset_id)
    
    def get_events_by_type(self, event_type: str) -> List[AssetEvent]:
        """
        Get events by type.
        """
        return self.event_repository.find_by_event_type(event_type)
    
    def get_events_by_severity(self, severity: str) -> List[AssetEvent]:
        """
        Get events by severity.
        """
        return self.event_repository.find_by_severity(severity)
    
    def get_critical_events(self) -> List[AssetEvent]:
        """
        Get all critical events.
        """
        return self.event_repository.find_critical_events()
    
    def get_user_events(self, user_id: uuid.UUID) -> List[AssetEvent]:
        """
        Get events by user.
        """
        return self.event_repository.find_by_user_id(user_id)
    
    def get_correlated_events(self, correlation_id: str) -> List[AssetEvent]:
        """
        Get events by correlation ID.
        """
        return self.event_repository.find_by_correlation_id(correlation_id)
    
    def get_events_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[AssetEvent]:
        """
        Get events within a date range.
        """
        return self.event_repository.find_by_date_range(start_date, end_date)
    
    def get_event_statistics(self) -> Dict[str, Any]:
        """
        Get event statistics.
        """
        total = self.event_repository.count()
        
        # By type
        created = self.event_repository.count_by_event_type(EventType.CREATED.value)
        assigned = self.event_repository.count_by_event_type(EventType.ASSIGNED.value)
        returned = self.event_repository.count_by_event_type(EventType.RETURNED.value)
        maintenance_started = self.event_repository.count_by_event_type(EventType.MAINTENANCE_STARTED.value)
        
        # By severity
        critical = len(self.get_critical_events())
        high = len(self.get_events_by_severity(EventSeverity.HIGH.value))
        medium = len(self.get_events_by_severity(EventSeverity.MEDIUM.value))
        
        return {
            'total': total,
            'by_type': {
                'created': created,
                'assigned': assigned,
                'returned': returned,
                'maintenance_started': maintenance_started,
            },
            'by_severity': {
                'critical': critical,
                'high': high,
                'medium': medium,
            }
        }
    
    def _update_timeline(self, asset_id: uuid.UUID, event_id: uuid.UUID) -> None:
        """Update asset timeline with new event."""
        timeline = self.timeline_repository.find_by_asset_id(asset_id)
        
        if timeline:
            timeline.add_event(event_id)
            self.timeline_repository.save(timeline)
        else:
            timeline = AssetTimeline(
                asset_id=asset_id,
                event_ids=[event_id]
            )
            timeline.validate()
            self.timeline_repository.save(timeline)
