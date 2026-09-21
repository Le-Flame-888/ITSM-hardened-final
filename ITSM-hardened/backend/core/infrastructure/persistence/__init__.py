"""
Persistence Layer - Core
Provides base repository interfaces and unit of work pattern.
"""

from .base_repository import BaseRepository, Repository
from .unit_of_work import UnitOfWork

__all__ = [
    'BaseRepository',
    'Repository',
    'UnitOfWork',
]
