"""
Queries - Core
Provides base classes for query objects following CQRS pattern.
"""

from .base_query import BaseQuery, QueryHandler

__all__ = [
    'BaseQuery',
    'QueryHandler',
]
