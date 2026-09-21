"""
Event Dispatcher
Domain service for dispatching events to handlers.
"""

from typing import List, Callable, Dict, Any
from abc import ABC, abstractmethod
from core.domain.events import DomainEvent, EventHandler
from ..entities.asset_event import AssetEvent
from ..value_objects.event_type import EventType
from ..value_objects.event_severity import EventSeverity


class EventDispatcher(ABC):
    """
    Abstract event dispatcher for handling domain events.
    Manages event handlers and dispatches events to appropriate handlers.
    """
    
    def __init__(self):
        self._handlers: Dict[str, List[EventHandler]] = {}
    
    def register_handler(self, handler: EventHandler) -> None:
        """Register an event handler."""
        for event_type in EventType:
            if handler.can_handle(event_type.value):
                if event_type.value not in self._handlers:
                    self._handlers[event_type.value] = []
                self._handlers[event_type.value].append(handler)
    
    def unregister_handler(self, handler: EventHandler) -> None:
        """Unregister an event handler."""
        for event_type in self._handlers:
            if handler in self._handlers[event_type]:
                self._handlers[event_type].remove(handler)
    
    def dispatch(self, event: AssetEvent) -> None:
        """Dispatch an event to registered handlers."""
        handlers = self._handlers.get(event.event_type, [])
        for handler in handlers:
            try:
                handler.handle(event)
            except Exception as e:
                # Log error but continue with other handlers
                print(f"Error in handler {handler.__class__.__name__}: {e}")
    
    def dispatch_async(self, event: AssetEvent) -> None:
        """Dispatch an event asynchronously (placeholder for async implementation)."""
        # In production, this would use a message queue or async task
        self.dispatch(event)
    
    def get_handler_count(self, event_type: str) -> int:
        """Get the number of handlers for an event type."""
        return len(self._handlers.get(event_type, []))
    
    def get_all_handler_counts(self) -> Dict[str, int]:
        """Get handler counts for all event types."""
        return {
            event_type.value: len(handlers)
            for event_type, handlers in self._handlers.items()
        }


class NotificationEventHandler(EventHandler):
    """
    Event handler for sending notifications based on events.
    """
    
    def handle(self, event: DomainEvent) -> None:
        """Handle the event by sending notifications."""
        if isinstance(event, AssetEvent):
            severity = EventSeverity.from_string(event.severity)
            
            if severity.requires_notification():
                self._send_notification(event)
            
            if severity.requires_immediate_action():
                self._send_urgent_notification(event)
    
    def can_handle(self, event_type: str) -> bool:
        """Check if this handler can handle the event type."""
        return True  # Handle all event types
    
    def _send_notification(self, event: AssetEvent) -> None:
        """Send a notification for the event."""
        # Placeholder for notification implementation
        print(f"Notification: {event.title} - {event.description}")
    
    def _send_urgent_notification(self, event: AssetEvent) -> None:
        """Send an urgent notification for critical events."""
        # Placeholder for urgent notification implementation
        print(f"URGENT: {event.title} - {event.description}")


class AuditEventHandler(EventHandler):
    """
    Event handler for audit logging.
    """
    
    def handle(self, event: DomainEvent) -> None:
        """Handle the event by logging to audit trail."""
        if isinstance(event, AssetEvent):
            self._log_to_audit(event)
    
    def can_handle(self, event_type: str) -> bool:
        """Check if this handler can handle the event type."""
        return True  # Handle all event types
    
    def _log_to_audit(self, event: AssetEvent) -> None:
        """Log the event to audit trail."""
        # Placeholder for audit logging implementation
        print(f"Audit Log: Asset {event.asset_id} - {event.event_type} - {event.title}")


class StatisticsEventHandler(EventHandler):
    """
    Event handler for updating statistics.
    """
    
    def handle(self, event: DomainEvent) -> None:
        """Handle the event by updating statistics."""
        if isinstance(event, AssetEvent):
            self._update_statistics(event)
    
    def can_handle(self, event_type: str) -> bool:
        """Check if this handler can handle the event type."""
        return True  # Handle all event types
    
    def _update_statistics(self, event: AssetEvent) -> None:
        """Update statistics based on the event."""
        # Placeholder for statistics update implementation
        print(f"Statistics Update: {event.event_type} for asset {event.asset_id}")
