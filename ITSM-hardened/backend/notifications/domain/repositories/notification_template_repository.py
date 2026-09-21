"""
Notification Template Repository Interface
Abstract repository for notification templates.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from ..entities.notification_template import NotificationTemplate


class NotificationTemplateRepository(ABC):
    """
    Abstract repository for notification templates.
    Defines the contract for template data access.
    """
    
    @abstractmethod
    def save(self, template: NotificationTemplate) -> NotificationTemplate:
        """Save a notification template."""
        pass
    
    @abstractmethod
    def find_by_id(self, id: uuid.UUID) -> Optional[NotificationTemplate]:
        """Find a notification template by ID."""
        pass
    
    @abstractmethod
    def find_by_code(self, code: str) -> Optional[NotificationTemplate]:
        """Find a notification template by code."""
        pass
    
    @abstractmethod
    def find_by_channel(self, channel: str) -> List[NotificationTemplate]:
        """Find notification templates by channel."""
        pass
    
    @abstractmethod
    def find_active(self) -> List[NotificationTemplate]:
        """Find all active notification templates."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[NotificationTemplate]:
        """Find all notification templates."""
        pass
    
    @abstractmethod
    def delete(self, id: uuid.UUID) -> None:
        """Delete a notification template."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total notification templates."""
        pass
