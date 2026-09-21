"""
In-App Notification Service
Domain service for managing in-app notifications.
"""

from typing import List, Optional
import uuid
from ..entities.notification import Notification
from ..repositories.notification_repository import NotificationRepository
from ..value_objects.notification_channel import NotificationChannel
from ..value_objects.notification_status import NotificationStatus
from core.domain.exceptions import ValidationException


class InAppNotificationService:
    """
    Domain service for managing in-app notifications.
    Handles notification display and user interaction logic.
    """
    
    def __init__(self, notification_repository: NotificationRepository):
        self.notification_repository = notification_repository
    
    def get_user_notifications(
        self,
        user_id: uuid.UUID,
        unread_only: bool = False,
        limit: int = 50
    ) -> List[Notification]:
        """
        Get notifications for a user.
        
        Args:
            user_id: The user's ID
            unread_only: Whether to return only unread notifications
            limit: Maximum number of notifications to return
        
        Returns:
            List of notifications
        """
        if unread_only:
            notifications = self.notification_repository.find_by_recipient_id_unread(user_id)
        else:
            notifications = self.notification_repository.find_by_recipient_id(user_id)
        
        # Sort by created_at descending and limit
        notifications.sort(key=lambda n: n.created_at, reverse=True)
        return notifications[:limit]
    
    def get_unread_count(self, user_id: uuid.UUID) -> int:
        """
        Get the count of unread notifications for a user.
        
        Args:
            user_id: The user's ID
        
        Returns:
            Count of unread notifications
        """
        return self.notification_repository.count_unread_by_recipient_id(user_id)
    
    def mark_as_read(self, notification_id: uuid.UUID, user_id: uuid.UUID) -> Notification:
        """
        Mark a notification as read.
        
        Args:
            notification_id: The notification's ID
            user_id: The user's ID (for authorization)
        
        Returns:
            The updated notification
        """
        notification = self.notification_repository.find_by_id(notification_id)
        if not notification:
            raise ValidationException(f"Notification not found: {notification_id}")
        
        if notification.recipient_id != user_id:
            raise ValidationException("Notification does not belong to this user")
        
        notification.mark_as_read()
        return self.notification_repository.save(notification)
    
    def mark_all_as_read(self, user_id: uuid.UUID) -> int:
        """
        Mark all notifications as read for a user.
        
        Args:
            user_id: The user's ID
        
        Returns:
            Number of notifications marked as read
        """
        unread_notifications = self.notification_repository.find_by_recipient_id_unread(user_id)
        count = 0
        
        for notification in unread_notifications:
            notification.mark_as_read()
            self.notification_repository.save(notification)
            count += 1
        
        return count
    
    def archive_notification(self, notification_id: uuid.UUID, user_id: uuid.UUID) -> Notification:
        """
        Archive a notification.
        
        Args:
            notification_id: The notification's ID
            user_id: The user's ID (for authorization)
        
        Returns:
            The updated notification
        """
        notification = self.notification_repository.find_by_id(notification_id)
        if not notification:
            raise ValidationException(f"Notification not found: {notification_id}")
        
        if notification.recipient_id != user_id:
            raise ValidationException("Notification does not belong to this user")
        
        notification.archive()
        return self.notification_repository.save(notification)
    
    def get_notification_summary(self, user_id: uuid.UUID) -> dict:
        """
        Get a summary of notifications for a user.
        
        Args:
            user_id: The user's ID
        
        Returns:
            Dictionary containing notification summary
        """
        total = self.notification_repository.count_by_recipient_id(user_id)
        unread = self.notification_repository.count_unread_by_recipient_id(user_id)
        
        return {
            'total': total,
            'unread': unread,
            'read': total - unread
        }
