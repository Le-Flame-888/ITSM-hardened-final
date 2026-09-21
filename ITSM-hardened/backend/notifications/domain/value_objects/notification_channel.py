"""
Notification Channel Value Object
Represents the channel for delivering notifications.
"""

from enum import Enum


class NotificationChannel(Enum):
    """Notification channel enumeration."""
    EMAIL = 'email'
    IN_APP = 'in_app'
    SMS = 'sms'
    MICROSOFT_TEAMS = 'microsoft_teams'
    SLACK = 'slack'
    
    CHOICES = [
        (EMAIL, 'Email'),
        (IN_APP, 'In-App'),
        (SMS, 'SMS'),
        (MICROSOFT_TEAMS, 'Microsoft Teams'),
        (SLACK, 'Slack'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'NotificationChannel':
        """Create NotificationChannel from string."""
        for channel in cls:
            if channel.value == value:
                return channel
        raise ValueError(f"Invalid notification channel: {value}")
    
    def is_supported(self) -> bool:
        """Check if channel is currently supported."""
        return self in [self.EMAIL, self.IN_APP]
    
    def requires_async_delivery(self) -> bool:
        """Check if channel requires async delivery."""
        return self in [self.EMAIL, self.SMS, self.MICROSOFT_TEAMS, self.SLACK]
