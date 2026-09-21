"""
Base Query Classes
Provides abstract base classes for queries following CQRS pattern.
"""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic

T = TypeVar('T')


class BaseQuery(ABC):
    """
    Abstract base class for queries.
    Queries represent requests for data without side effects.
    """
    
    @abstractmethod
    def validate(self) -> None:
        """
        Validate the query.
        Raises ValidationException if invalid.
        """
        pass


class QueryHandler(ABC, Generic[T]):
    """
    Abstract base class for query handlers.
    Query handlers execute queries and return results.
    """
    
    @abstractmethod
    def handle(self, query: BaseQuery) -> T:
        """
        Handle the query and return a result.
        """
        pass
    
    @abstractmethod
    def can_handle(self, query: BaseQuery) -> bool:
        """
        Check if this handler can handle the given query.
        """
        pass
