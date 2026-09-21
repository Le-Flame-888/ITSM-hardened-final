"""
Notification Entity
Represents a notification to be sent to a user.
"""

import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException
from ..value_objects.notification_channel import NotificationChannel
from ..value_objects.notification_status import NotificationStatus
from ..value_objects.notification_priority import NotificationPriority


class Notification(Entity):
    """
    Represents a notification to be sent to a user.
    Supports multiple channels and tracks delivery status.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        recipient_id: Optional[uuid.UUID] = None,
        channels: Optional[List[str]] = None,
        status: str = NotificationStatus.PENDING.value,
        priority: str = NotificationPriority.NORMAL.value,
        subject: str = '',
        message: str = '',
        template_id: Optional[uuid.UUID] = None,
        template_data: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        sent_at: Optional[datetime] = None,
        delivered_at: Optional[datetime] = None,
        read_at: Optional[datetime] = None,
        error_message: Optional[str] = None,
        retry_count: int = 0,
        max_retries: int = 3,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.recipient_id = recipient_id
        self.channels = channels or [NotificationChannel.IN_APP.value]
        self.status = status
        self.priority = priority
        self.subject = subject
        self.message = message
        self.template_id = template_id
        self.template_data = template_data or {}
        self.metadata = metadata or {}
        self.sent_at = sent_at
        self.delivered_at = delivered_at
        self.read_at = read_at
        self.error_message = error_message
        self.retry_count = retry_count
        self.max_retries = max_retries
    
    def validate(self) -> None:
        """Validate notification data."""
        if not self.recipient_id:
            raise ValidationException("Recipient ID is required", field='recipient_id')
        
        if not self.subject or len(self.subject.strip()) < 3:
            raise ValidationException("Subject must be at least 3 characters", field='subject')
        
        if not self.message or len(self.message.strip()) < 10:
            raise ValidationException("Message must be at least 10 characters", field='message')
        
        for channel in self.channels:
            try:
                NotificationChannel.from_string(channel)
            except ValueError:
                raise ValidationException(f"Invalid channel: {channel}", field='channels')
        
        try:
            NotificationStatus.from_string(self.status)
        except ValueError:
            raise ValidationException(f"Invalid status: {self.status}", field='status')
        
        try:
            NotificationPriority.from_string(self.priority)
        except ValueError:
            raise ValidationException(f"Invalid priority: {self.priority}", field='priority')
        
        if self.retry_count < 0:
            raise ValidationException("Retry count cannot be negative", field='retry_count')
        
        if self.max_retries < 0:
            raise ValidationException("Max retries cannot be negative", field='max_retries')
    
    def mark_as_sent(self) -> None:
        """Mark notification as sent."""
        self.status = NotificationStatus.SENT.value
        self.sent_at = datetime.utcnow()
        self.mark_as_updated()
    
    def mark_as_delivered(self) -> None:
        """Mark notification as delivered."""
        self.status = NotificationStatus.DELIVERED.value
        self.delivered_at = datetime.utcnow()
        self.mark_as_updated()
    
    def mark_as_read(self) -> None:
        """Mark notification as read."""
        self.status = NotificationStatus.READ.value
        self.read_at = datetime.utcnow()
        self.mark_as_updated()
    
    def mark_as_failed(self, error_message: str) -> None:
        """Mark notification as failed."""
        self.status = NotificationStatus.FAILED.value
        self.error_message = error_message
        self.retry_count += 1
        self.mark_as_updated()
    
    def archive(self) -> None:
        """Archive the notification."""
        self.status = NotificationStatus.ARCHIVED.value
        self.mark_as_updated()
    
    def can_retry(self) -> bool:
        """Check if notification can be retried."""
        return self.status == NotificationStatus.FAILED.value and self.retry_count < self.max_retries
    
    def retry(self) -> None:
        """Retry sending the notification."""
        if not self.can_retry():
            raise ValidationException("Notification cannot be retried")
        
        self.status = NotificationStatus.PENDING.value
        self.error_message = None
        self.mark_as_updated()
    
    def add_channel(self, channel: str) -> None:
        """Add a delivery channel."""
        try:
            NotificationChannel.from_string(channel)
        except ValueError:
            raise ValidationException(f"Invalid channel: {channel}")
        
        if channel not in self.channels:
            self.channels.append(channel)
            self.mark_as_updated()
    
    def to_dict(self) -> dict:
        """Convert notification to dictionary representation."""
        data = super().to_dict()
        data.update({
            'recipient_id': str(self.recipient_id) if self.recipient_id else None,
            'channels': self.channels,
            'status': self.status,
            'priority': self.priority,
            'subject': self.subject,
            'message': self.message,
            'template_id': str(self.template_id) if self.template_id else None,
            'template_data': self.template_data,
            'metadata': self.metadata,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'delivered_at': self.delivered_at.isoformat() if self.delivered_at else None,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'error_message': self.error_message,
            'retry_count': self.retry_count,
            'max_retries': self.max_retries,
            'can_retry': self.can_retry(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the notification."""
        return f"Notification(id={self._id}, recipient={self.recipient_id}, status={self.status})"
