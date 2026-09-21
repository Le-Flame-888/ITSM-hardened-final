"""
Base DTO Class
Provides abstract base class for Data Transfer Objects.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseDTO(ABC):
    """
    Abstract base class for Data Transfer Objects.
    DTOs are used to transfer data between layers.
    """
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert DTO to dictionary representation.
        """
        pass
    
    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaseDTO':
        """
        Create DTO from dictionary representation.
        """
        pass
