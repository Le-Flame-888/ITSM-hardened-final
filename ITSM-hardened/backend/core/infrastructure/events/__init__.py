"""
Event Infrastructure - Core
Provides event bus and event dispatcher for domain events.
"""

from .event_bus import EventBus
from .event_dispatcher import EventDispatcher

__all__ = [
    'EventBus',
    'EventDispatcher',
]
