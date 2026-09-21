"""
Base Value Object Classes
Provides abstract base class for value objects following DDD principles.
"""

from abc import ABC, abstractmethod
from typing import Any


class ValueObject(ABC):
    """
    Abstract base class for value objects.
    Value objects are immutable and defined by their attributes, not identity.
    """
    
    def __eq__(self, other: Any) -> bool:
        """Value objects are equal if all their attributes are equal."""
        if not isinstance(other, type(self)):
            return False
        return self._get_values() == other._get_values()
    
    def __hash__(self) -> int:
        """Hash based on all attributes."""
        return hash(tuple(self._get_values().values()))
    
    def __repr__(self) -> str:
        """String representation of the value object."""
        values = ', '.join(f'{k}={v}' for k, v in self._get_values().items())
        return f"{self.__class__.__name__}({values})"
    
    @abstractmethod
    def _get_values(self) -> dict:
        """
        Get all attributes of the value object.
        Must be implemented by subclasses.
        """
        pass
    
    def to_dict(self) -> dict:
        """Convert value object to dictionary representation."""
        return self._get_values()
