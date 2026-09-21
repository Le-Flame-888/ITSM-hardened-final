"""
Event Bus
Provides a simple event bus for publishing and subscribing to domain events.
"""

from typing import List, Callable, Dict
from core.domain.events import DomainEvent, EventHandler


class EventBus:
    """
    Simple event bus for domain events.
    Allows publishing events and subscribing handlers.
    """
    
    def __init__(self):
        self._handlers: Dict[str, List[EventHandler]] = {}
    
    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        """Subscribe a handler to a specific event type."""
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
    
    def unsubscribe(self, event_type: str, handler: EventHandler) -> None:
        """Unsubscribe a handler from a specific event type."""
        if event_type in self._handlers:
            self._handlers[event_type].remove(handler)
            if not self._handlers[event_type]:
                del self._handlers[event_type]
    
    def publish(self, event: DomainEvent) -> None:
        """Publish an event to all subscribed handlers."""
        event_type = event.event_type()
        if event_type in self._handlers:
            for handler in self._handlers[event_type]:
                if handler.can_handle(event_type):
                    handler.handle(event)
    
    def publish_batch(self, events: List[DomainEvent]) -> None:
        """Publish multiple events in batch."""
        for event in events:
            self.publish(event)
    
    def clear_handlers(self) -> None:
        """Clear all handlers (useful for testing)."""
        self._handlers.clear()
