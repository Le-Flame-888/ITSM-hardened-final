"""
Base Entity Classes
Provides abstract base classes for domain entities following DDD principles.
"""

import uuid
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime


class BaseEntity(ABC):
    """
    Abstract base class for all domain entities.
    Provides common functionality like equality, identity, and event tracking.
    """
    
    def __init__(self, id: Optional[uuid.UUID] = None):
        self._id = id or uuid.uuid4()
        self._domain_events: List['DomainEvent'] = []
    
    @property
    def id(self) -> uuid.UUID:
        """Get the entity's unique identifier."""
        return self._id
    
    def __eq__(self, other: Any) -> bool:
        """Entities are equal if they have the same ID and type."""
        if not isinstance(other, type(self)):
            return False
        return self._id == other._id
    
    def __hash__(self) -> int:
        """Hash based on entity ID."""
        return hash(self._id)
    
    def __repr__(self) -> str:
        """String representation of the entity."""
        return f"{self.__class__.__name__}(id={self._id})"
    
    def add_domain_event(self, event: 'DomainEvent') -> None:
        """Add a domain event to the entity."""
        self._domain_events.append(event)
    
    def clear_domain_events(self) -> None:
        """Clear all domain events from the entity."""
        self._domain_events.clear()
    
    @property
    def domain_events(self) -> List['DomainEvent']:
        """Get all domain events for this entity."""
        return self._domain_events.copy()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert entity to dictionary representation."""
        return {
            'id': str(self._id),
            'type': self.__class__.__name__,
        }


class Entity(BaseEntity):
    """
    Base class for entities with timestamps.
    Extends BaseEntity with created_at and updated_at timestamps.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id)
        self._created_at = created_at or datetime.utcnow()
        self._updated_at = updated_at or datetime.utcnow()
    
    @property
    def created_at(self) -> datetime:
        """Get the creation timestamp."""
        return self._created_at
    
    @property
    def updated_at(self) -> datetime:
        """Get the last update timestamp."""
        return self._updated_at
    
    def mark_as_updated(self) -> None:
        """Mark the entity as updated."""
        self._updated_at = datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert entity to dictionary representation."""
        data = super().to_dict()
        data.update({
            'created_at': self._created_at.isoformat(),
            'updated_at': self._updated_at.isoformat(),
        })
        return data


class AggregateRoot(Entity):
    """
    Base class for aggregate roots.
    An aggregate root is an entity that controls access to other entities within the aggregate.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
    
    def add_domain_event(self, event: 'DomainEvent') -> None:
        """Add a domain event to the aggregate root."""
        super().add_domain_event(event)
