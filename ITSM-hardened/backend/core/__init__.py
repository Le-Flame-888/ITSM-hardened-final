"""
Core Shared Kernel
Provides base classes, utilities, and common infrastructure for all domains.
"""

from core.domain.entities import BaseEntity, Entity
from core.domain.value_objects import ValueObject
from core.domain.events import DomainEvent
from core.domain.exceptions import (
    DomainException,
    ValidationException,
    NotFoundException,
    BusinessRuleException
)
from core.domain.types import UUID, DateTime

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
