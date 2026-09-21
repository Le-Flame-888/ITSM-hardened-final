"""
Unit of Work Pattern
Provides a way to group multiple repository operations into a single transaction.
"""

from abc import ABC, abstractmethod
from typing import Dict, Type, Optional
import uuid


class UnitOfWork(ABC):
    """
    Abstract base class for Unit of Work implementation.
    Manages transactions and repository instances.
    """
    
    def __init__(self):
        self._repositories: Dict[Type, object] = {}
    
    @abstractmethod
    def __enter__(self):
        """Enter the unit of work context."""
        pass
    
    @abstractmethod
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit the unit of work context."""
        pass
    
    @abstractmethod
    def commit(self) -> None:
        """Commit the transaction."""
        pass
    
    @abstractmethod
    def rollback(self) -> None:
        """Rollback the transaction."""
        pass
    
    def get_repository(self, repository_type: Type) -> object:
        """Get a repository instance by type."""
        if repository_type not in self._repositories:
            raise ValueError(f"Repository {repository_type} not registered")
        return self._repositories[repository_type]
    
    def register_repository(self, repository_type: Type, repository: object) -> None:
        """Register a repository instance."""
        self._repositories[repository_type] = repository
