"""
Notification Repository Interface
Abstract repository for notifications.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from datetime import datetime
from ..entities.notification import Notification


class NotificationRepository(ABC):
    """
    Abstract repository for notifications.
    Defines the contract for notification data access.
    """
    
    @abstractmethod
    def save(self, notification: Notification) -> Notification:
        """Save a notification."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[Notification]:
        """Find a notification by ID."""
        pass
    
    @abstractmethod
    def find_by_recipient_id(self, recipient_id: uuid.UUID) -> List[Notification]:
        """Find notifications for a recipient."""
        pass
    
    @abstractmethod
    def find_by_recipient_id_unread(self, recipient_id: uuid.UUID) -> List[Notification]:
        """Find unread notifications for a recipient."""
        pass
    
    @abstractmethod
    def find_by_status(self, status: str) -> List[Notification]:
        """Find notifications by status."""
        pass
    
    @abstractmethod
    def find_by_priority(self, priority: str) -> List[Notification]:
        """Find notifications by priority."""
        pass
    
    @abstractmethod
    def find_by_channel(self, channel: str) -> List[Notification]:
        """Find notifications by channel."""
        pass
    
    @abstractmethod
    def find_pending_retry(self) -> List[Notification]:
        """Find notifications pending retry."""
        pass
    
    @abstractmethod
    def find_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[Notification]:
        """Find notifications within a date range."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Notification]:
        """Find all notifications."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete a notification."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total notifications."""
        pass
    
    @abstractmethod
    def count_by_recipient_id(self, recipient_id: uuid.UUID) -> int:
        """Count notifications for a recipient."""
        pass
    
    @abstractmethod
    def count_unread_by_recipient_id(self, recipient_id: uuid.UUID) -> int:
        """Count unread notifications for a recipient."""
        pass
