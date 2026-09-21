"""
Notification Service
Domain service for notification management.
"""

from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from ..entities.notification import Notification
from ..entities.notification_template import NotificationTemplate
from ..repositories.notification_repository import NotificationRepository
from ..repositories.notification_template_repository import NotificationTemplateRepository
from ..value_objects.notification_channel import NotificationChannel
from ..value_objects.notification_status import NotificationStatus
from ..value_objects.notification_priority import NotificationPriority
from core.domain.exceptions import ValidationException


class NotificationService:
    """
    Domain service for notification management.
    Handles business logic for creating, sending, and managing notifications.
    """
    
    def __init__(
        self,
        notification_repository: NotificationRepository,
        template_repository: NotificationTemplateRepository
    ):
        self.notification_repository = notification_repository
        self.template_repository = template_repository
    
    def create_notification(
        self,
        recipient_id: uuid.UUID,
        subject: str,
        message: str,
        channels: Optional[List[str]] = None,
        priority: str = NotificationPriority.NORMAL.value,
        template_id: Optional[uuid.UUID] = None,
        template_data: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Notification:
        """
        Create a new notification.
        """
        notification = Notification(
            recipient_id=recipient_id,
            channels=channels or [NotificationChannel.IN_APP.value],
            status=NotificationStatus.PENDING.value,
            priority=priority,
            subject=subject,
            message=message,
            template_id=template_id,
            template_data=template_data,
            metadata=metadata
        )
        notification.validate()
        
        return self.notification_repository.save(notification)
    
    def create_notification_from_template(
        self,
        recipient_id: uuid.UUID,
        template_code: str,
        template_data: Dict[str, Any],
        channels: Optional[List[str]] = None,
        priority: str = NotificationPriority.NORMAL.value,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Notification:
        """
        Create a notification from a template.
        """
        template = self.template_repository.find_by_code(template_code)
        if not template:
            raise ValidationException(f"Template not found: {template_code}")
        
        if not template.is_active:
            raise ValidationException(f"Template is not active: {template_code}")
        
        # Render templates
        subject = template.render_subject(template_data)
        message = template.render_message(template_data)
        
        notification = Notification(
            recipient_id=recipient_id,
            channels=channels or [template.channel],
            status=NotificationStatus.PENDING.value,
            priority=priority,
            subject=subject,
            message=message,
            template_id=template.id,
            template_data=template_data,
            metadata=metadata
        )
        notification.validate()
        
        return self.notification_repository.save(notification)
    
    def send_notification(self, notification_id: uuid.UUID) -> Notification:
        """
        Send a notification (mark as sent).
        """
        notification = self.notification_repository.find_by_id(notification_id)
        if not notification:
            raise ValidationException(f"Notification not found: {notification_id}")
        
        notification.mark_as_sent()
        return self.notification_repository.save(notification)
    
    def mark_as_delivered(self, notification_id: uuid.UUID) -> Notification:
        """
        Mark a notification as delivered.
        """
        notification = self.notification_repository.find_by_id(notification_id)
        if not notification:
            raise ValidationException(f"Notification not found: {notification_id}")
        
        notification.mark_as_delivered()
        return self.notification_repository.save(notification)
    
    def mark_as_read(self, notification_id: uuid.UUID) -> Notification:
        """
        Mark a notification as read.
        """
        notification = self.notification_repository.find_by_id(notification_id)
        if not notification:
            raise ValidationException(f"Notification not found: {notification_id}")
        
        notification.mark_as_read()
        return self.notification_repository.save(notification)
    
    def mark_as_failed(self, notification_id: uuid.UUID, error_message: str) -> Notification:
        """
        Mark a notification as failed.
        """
        notification = self.notification_repository.find_by_id(notification_id)
        if not notification:
            raise ValidationException(f"Notification not found: {notification_id}")
        
        notification.mark_as_failed(error_message)
        return self.notification_repository.save(notification)
    
    def retry_notification(self, notification_id: uuid.UUID) -> Notification:
        """
        Retry a failed notification.
        """
        notification = self.notification_repository.find_by_id(notification_id)
        if not notification:
            raise ValidationException(f"Notification not found: {notification_id}")
        
        notification.retry()
        return self.notification_repository.save(notification)
    
    def archive_notification(self, notification_id: uuid.UUID) -> Notification:
        """
        Archive a notification.
        """
        notification = self.notification_repository.find_by_id(notification_id)
        if not notification:
            raise ValidationException(f"Notification not found: {notification_id}")
        
        notification.archive()
        return self.notification_repository.save(notification)
    
    def get_user_notifications(self, user_id: uuid.UUID) -> List[Notification]:
        """
        Get all notifications for a user.
        """
        return self.notification_repository.find_by_recipient_id(user_id)
    
    def get_user_unread_notifications(self, user_id: uuid.UUID) -> List[Notification]:
        """
        Get unread notifications for a user.
        """
        return self.notification_repository.find_by_recipient_id_unread(user_id)
    
    def get_pending_retry_notifications(self) -> List[Notification]:
        """
        Get notifications pending retry.
        """
        return self.notification_repository.find_pending_retry()
    
    def get_notification_statistics(self) -> Dict[str, Any]:
        """
        Get notification statistics.
        """
        total = self.notification_repository.count()
        pending = self.notification_repository.count_by_status(NotificationStatus.PENDING.value)
        sent = self.notification_repository.count_by_status(NotificationStatus.SENT.value)
        delivered = self.notification_repository.count_by_status(NotificationStatus.DELIVERED.value)
        failed = self.notification_repository.count_by_status(NotificationStatus.FAILED.value)
        read = self.notification_repository.count_by_status(NotificationStatus.READ.value)
        
        return {
            'total': total,
            'pending': pending,
            'sent': sent,
            'delivered': delivered,
            'failed': failed,
            'read': read,
            'success_rate': ((delivered + read) / total * 100) if total > 0 else 0
        }
