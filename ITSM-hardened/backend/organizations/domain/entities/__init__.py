"""
Organization Domain Entities
Contains Ministry, Direction, Service, Office, and Location entities.
"""

from .ministry import Ministry
from .direction import Direction
from .service import Service
from .office import Office
from .location import Location

__all__ = [
    'Ministry',
    'Direction',
    'Service',
    'Office',
    'Location',
]
