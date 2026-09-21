"""
Infrastructure Layer - Core
Provides base repository interfaces, event bus, and shared infrastructure components.
"""

from .persistence.base_repository import BaseRepository, Repository
from .persistence.unit_of_work import UnitOfWork
from .events.event_bus import EventBus
from .events.event_dispatcher import EventDispatcher

__all__ = [
    'BaseRepository',
    'Repository',
    'UnitOfWork',
    'EventBus',
    'EventDispatcher',
]
