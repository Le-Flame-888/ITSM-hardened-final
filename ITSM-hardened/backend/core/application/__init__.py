"""
Application Layer - Core
Provides base classes for commands, queries, and DTOs.
"""

from .commands.base_command import BaseCommand, CommandHandler
from .queries.base_query import BaseQuery, QueryHandler
from .dto.base_dto import BaseDTO

__all__ = [
    'BaseCommand',
    'CommandHandler',
    'BaseQuery',
    'QueryHandler',
    'BaseDTO',
]
