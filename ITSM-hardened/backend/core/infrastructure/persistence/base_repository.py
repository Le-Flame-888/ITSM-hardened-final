"""
Base Repository Classes
Provides abstract base classes for repositories following the Repository pattern.
"""

from abc import ABC, abstractmethod
from typing import List, Optional, TypeVar, Generic
import uuid

T = TypeVar('T')


class BaseRepository(ABC, Generic[T]):
    """
    Abstract base class for repositories.
    Defines the contract for data access operations.
    """
    
    @abstractmethod
    def save(self, entity: T) -> T:
        """Save an entity to the repository."""
        pass
    
    @abstractmethod
    def delete(self, entity: T) -> None:
        """Delete an entity from the repository."""
        pass
    
    @abstractmethod
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[T]:
        """Find an entity by its ID."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[T]:
        """Find all entities in the repository."""
        pass
    
    @abstractmethod
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if an entity with the given ID exists."""
        pass


class Repository(BaseRepository[T], ABC):
    """
    Extended repository with common query methods.
    """
    
    @abstractmethod
    def find_by_criteria(self, criteria: dict) -> List[T]:
        """Find entities matching the given criteria."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count all entities in the repository."""
        pass
    
    @abstractmethod
    def count_by_criteria(self, criteria: dict) -> int:
        """Count entities matching the given criteria."""
        pass
