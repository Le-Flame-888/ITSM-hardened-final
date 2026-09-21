"""
Email Notification Service
Domain service for sending email notifications.
"""

from typing import Optional, Dict, Any
import uuid
from ..entities.notification import Notification
from ..value_objects.notification_channel import NotificationChannel
from core.domain.exceptions import ValidationException


class EmailNotificationService:
    """
    Domain service for sending email notifications.
    Handles email composition and delivery logic.
    """
    
    def __init__(self, smtp_host: str, smtp_port: int, smtp_username: str, smtp_password: str):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_username = smtp_username
        self.smtp_password = smtp_password
    
    def send_email(
        self,
        notification: Notification,
        recipient_email: str,
        sender_email: Optional[str] = None
    ) -> bool:
        """
        Send an email notification.
        
        Args:
            notification: The notification to send
            recipient_email: The recipient's email address
            sender_email: Optional sender email address
        
        Returns:
            True if successful, False otherwise
        """
        # Placeholder implementation
        # In production, this would use smtplib or a service like SendGrid
        print(f"Sending email to {recipient_email}")
        print(f"Subject: {notification.subject}")
        print(f"Message: {notification.message}")
        
        return True
    
    def validate_email(self, email: str) -> bool:
        """
        Validate an email address.
        
        Args:
            email: The email address to validate
        
        Returns:
            True if valid, False otherwise
        """
        if not email or '@' not in email:
            return False
        
        parts = email.split('@')
        if len(parts) != 2:
            return False
        
        local, domain = parts
        if not local or not domain:
            return False
        
        if '.' not in domain:
            return False
        
        return True
    
    def send_bulk_emails(
        self,
        notifications: list,
        recipient_emails: list,
        sender_email: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send bulk email notifications.
        
        Args:
            notifications: List of notifications to send
            recipient_emails: List of recipient email addresses
            sender_email: Optional sender email address
        
        Returns:
            Dictionary containing send results
        """
        results = {
            'total': len(notifications),
            'successful': 0,
            'failed': 0,
            'errors': []
        }
        
        for notification, email in zip(notifications, recipient_emails):
            try:
                if not self.validate_email(email):
                    raise ValidationException(f"Invalid email: {email}")
                
                success = self.send_email(notification, email, sender_email)
                if success:
                    results['successful'] += 1
                else:
                    results['failed'] += 1
                    results['errors'].append(f"Failed to send to {email}")
            except Exception as e:
                results['failed'] += 1
                results['errors'].append(f"Error sending to {email}: {str(e)}")
        
        return results
