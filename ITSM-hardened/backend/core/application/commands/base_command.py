"""
Base Command Classes
Provides abstract base classes for commands following CQRS pattern.
"""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, Optional
import uuid

T = TypeVar('T')


class BaseCommand(ABC):
    """
    Abstract base class for commands.
    Commands represent intent to change system state.
    """
    
    def __init__(self):
        self._correlation_id: Optional[str] = None
    
    @property
    def correlation_id(self) -> Optional[str]:
        """Get the correlation ID for linking related operations."""
        return self._correlation_id
    
    @correlation_id.setter
    def correlation_id(self, value: str) -> None:
        """Set the correlation ID."""
        self._correlation_id = value
    
    @abstractmethod
    def validate(self) -> None:
        """
        Validate the command.
        Raises ValidationException if invalid.
        """
        pass


class CommandHandler(ABC, Generic[T]):
    """
    Abstract base class for command handlers.
    Command handlers execute commands and return results.
    """
    
    @abstractmethod
    def handle(self, command: BaseCommand) -> T:
        """
        Handle the command and return a result.
        """
        pass
    
    @abstractmethod
    def can_handle(self, command: BaseCommand) -> bool:
        """
        Check if this handler can handle the given command.
        """
        pass
