"""
Unit tests for EventService
"""

import pytest
import uuid
from datetime import datetime
from events.domain.services.event_service import EventService
from events.domain.entities.asset_event import AssetEvent
from events.domain.entities.asset_timeline import AssetTimeline
from events.domain.value_objects.event_type import EventType
from events.domain.value_objects.event_severity import EventSeverity
from core.domain.exceptions import ValidationException


class MockEventRepository:
    """Mock repository for testing."""
    
    def __init__(self):
        self.events = {}
    
    def save(self, event: AssetEvent) -> AssetEvent:
        self.events[event.id] = event
        return event
    
    def find_by_id(self, id: uuid.UUID):
        return self.events.get(id)
    
    def find_by_asset_id(self, asset_id: uuid.UUID):
        return [e for e in self.events.values() if e.asset_id == asset_id]
    
    def find_by_asset_id_ordered(self, asset_id: uuid.UUID):
        events = self.find_by_asset_id(asset_id)
        events.sort(key=lambda e: e.created_at, reverse=True)
        return events
    
    def find_by_event_type(self, event_type: str):
        return [e for e in self.events.values() if e.event_type == event_type]
    
    def find_by_severity(self, severity: str):
        return [e for e in self.events.values() if e.severity == severity]
    
    def find_critical_events(self):
        return [e for e in self.events.values() if e.severity == EventSeverity.CRITICAL.value]
    
    def count(self):
        return len(self.events)
    
    def count_by_event_type(self, event_type: str):
        return len(self.find_by_event_type(event_type))


class MockTimelineRepository:
    """Mock timeline repository for testing."""
    
    def __init__(self):
        self.timelines = {}
    
    def save(self, timeline: AssetTimeline) -> AssetTimeline:
        self.timelines[timeline.id] = timeline
        return timeline
    
    def find_by_asset_id(self, asset_id: uuid.UUID):
        return [t for t in self.timelines.values() if t.asset_id == asset_id]
    
    def find_by_id(self, id: uuid.UUID):
        return self.timelines.get(id)
    
    def count(self):
        return len(self.timelines)


@pytest.fixture
def event_repository():
    return MockEventRepository()


@pytest.fixture
def timeline_repository():
    return MockTimelineRepository()


@pytest.fixture
def event_service(event_repository, timeline_repository):
    return EventService(event_repository, timeline_repository)


@pytest.fixture
def sample_asset_id():
    return uuid.uuid4()


@pytest.fixture
def sample_user_id():
    return uuid.uuid4()


class TestEventService:
    """Test cases for EventService."""
    
    def test_create_event(self, event_service, sample_asset_id, sample_user_id):
        """Test creating a new event."""
        event = event_service.create_event(
            asset_id=sample_asset_id,
            event_type=EventType.CREATED.value,
            title='Asset created',
            severity=EventSeverity.INFO.value,
            user_id=sample_user_id
        )
        
        assert event is not None
        assert event.asset_id == sample_asset_id
        assert event.event_type == EventType.CREATED.value
        assert event.title == 'Asset created'
    
    def test_create_lifecycle_event(self, event_service, sample_asset_id, sample_user_id):
        """Test creating a lifecycle event."""
        event = event_service.create_lifecycle_event(
            asset_id=sample_asset_id,
            event_type=EventType.ASSIGNED.value,
            title='Asset assigned',
            user_id=sample_user_id
        )
        
        assert event is not None
        assert event.event_type == EventType.ASSIGNED.value
        assert event.severity == EventSeverity.MEDIUM.value
    
    def test_create_critical_event(self, event_service, sample_asset_id):
        """Test creating a critical event."""
        event = event_service.create_critical_event(
            asset_id=sample_asset_id,
            event_type=EventType.MAINTENANCE_STARTED.value,
            title='Critical maintenance required'
        )
        
        assert event is not None
        assert event.severity == EventSeverity.CRITICAL.value
    
    def test_get_asset_events(self, event_service, sample_asset_id):
        """Test getting events for an asset."""
        # Create multiple events
        event_service.create_event(
            asset_id=sample_asset_id,
            event_type=EventType.CREATED.value,
            title='Asset created'
        )
        event_service.create_event(
            asset_id=sample_asset_id,
            event_type=EventType.ASSIGNED.value,
            title='Asset assigned'
        )
        
        events = event_service.get_asset_events(sample_asset_id)
        assert len(events) == 2
    
    def test_get_critical_events(self, event_service, sample_asset_id):
        """Test getting critical events."""
        event_service.create_critical_event(
            asset_id=sample_asset_id,
            event_type=EventType.MAINTENANCE_STARTED.value,
            title='Critical maintenance'
        )
        
        critical_events = event_service.get_critical_events()
        assert len(critical_events) >= 1
    
    def test_get_event_statistics(self, event_service, sample_asset_id):
        """Test getting event statistics."""
        event_service.create_event(
            asset_id=sample_asset_id,
            event_type=EventType.CREATED.value,
            title='Asset created'
        )
        event_service.create_event(
            asset_id=sample_asset_id,
            event_type=EventType.ASSIGNED.value,
            title='Asset assigned'
        )
        
        stats = event_service.get_event_statistics()
        assert 'total' in stats
        assert 'by_type' in stats
        assert 'by_severity' in stats


class TestAssetEvent:
    """Test cases for AssetEvent entity."""
    
    def test_event_creation(self, sample_asset_id):
        """Test creating an event."""
        event = AssetEvent(
            asset_id=sample_asset_id,
            event_type=EventType.CREATED.value,
            severity=EventSeverity.INFO.value,
            title='Asset created'
        )
        
        assert event.asset_id == sample_asset_id
        assert event.event_type == EventType.CREATED.value
        assert event.severity == EventSeverity.INFO.value
    
    def test_event_validation(self, sample_asset_id):
        """Test event validation."""
        event = AssetEvent(
            asset_id=sample_asset_id,
            event_type=EventType.CREATED.value,
            severity=EventSeverity.INFO.value,
            title='Asset created'
        )
        
        event.validate()
    
    def test_event_validation_missing_title(self, sample_asset_id):
        """Test validation with missing title."""
        event = AssetEvent(
            asset_id=sample_asset_id,
            event_type=EventType.CREATED.value,
            severity=EventSeverity.INFO.value,
            title=''
        )
        
        with pytest.raises(ValidationException):
            event.validate()


class TestEventType:
    """Test cases for EventType value object."""
    
    def test_from_string(self):
        """Test creating EventType from string."""
        event_type = EventType.from_string('created')
        assert event_type == EventType.CREATED
    
    def test_is_lifecycle_event(self):
        """Test checking if event is lifecycle event."""
        assert EventType.CREATED.is_lifecycle_event()
        assert EventType.ASSIGNED.is_lifecycle_event()
        assert not EventType.UPDATED.is_lifecycle_event()
    
    def test_is_maintenance_event(self):
        """Test checking if event is maintenance event."""
        assert EventType.MAINTENANCE_STARTED.is_maintenance_event()
        assert EventType.MAINTENANCE_COMPLETED.is_maintenance_event()
        assert not EventType.CREATED.is_maintenance_event()


class TestEventSeverity:
    """Test cases for EventSeverity value object."""
    
    def test_from_string(self):
        """Test creating EventSeverity from string."""
        severity = EventSeverity.from_string('critical')
        assert severity == EventSeverity.CRITICAL
    
    def test_requires_notification(self):
        """Test checking if severity requires notification."""
        assert EventSeverity.HIGH.requires_notification()
        assert EventSeverity.CRITICAL.requires_notification()
        assert not EventSeverity.INFO.requires_notification()
    
    def test_requires_immediate_action(self):
        """Test checking if severity requires immediate action."""
        assert EventSeverity.CRITICAL.requires_immediate_action()
        assert not EventSeverity.HIGH.requires_immediate_action()
