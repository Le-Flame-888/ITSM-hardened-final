"""
Event Dispatcher
Provides synchronous and asynchronous event dispatching capabilities.
"""

from typing import List, Optional
from core.domain.events import DomainEvent, EventHandler
from .event_bus import EventBus


class EventDispatcher:
    """
    Event dispatcher that uses an event bus to dispatch events.
    Can dispatch events synchronously or asynchronously.
    """
    
    def __init__(self, event_bus: Optional[EventBus] = None):
        self._event_bus = event_bus or EventBus()
    
    @property
    def event_bus(self) -> EventBus:
        """Get the underlying event bus."""
        return self._event_bus
    
    def dispatch(self, event: DomainEvent) -> None:
        """Dispatch a single event synchronously."""
        self._event_bus.publish(event)
    
    def dispatch_async(self, event: DomainEvent) -> None:
        """
        Dispatch a single event asynchronously.
        For now, this is synchronous but can be extended with Celery/asyncio.
        """
        self._event_bus.publish(event)
    
    def dispatch_batch(self, events: List[DomainEvent]) -> None:
        """Dispatch multiple events synchronously."""
        self._event_bus.publish_batch(events)
    
    def register_handler(self, event_type: str, handler: EventHandler) -> None:
        """Register a handler for a specific event type."""
        self._event_bus.subscribe(event_type, handler)
    
    def unregister_handler(self, event_type: str, handler: EventHandler) -> None:
        """Unregister a handler for a specific event type."""
        self._event_bus.unsubscribe(event_type, handler)
