"""
Domain Layer - Core
Contains base classes for domain entities, value objects, events, and exceptions.
"""

from .entities import BaseEntity, Entity
from .value_objects import ValueObject
from .events import DomainEvent
from .exceptions import (
    DomainException,
    ValidationException,
    NotFoundException,
    BusinessRuleException
)
from .types import UUID, DateTime

__all__ = [
    'BaseEntity',
    'Entity',
    'ValueObject',
    'DomainEvent',
    'DomainException',
    'ValidationException',
    'NotFoundException',
    'BusinessRuleException',
    'UUID',
    'DateTime',
]
