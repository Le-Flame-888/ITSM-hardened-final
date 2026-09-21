"""
Notification Template Entity
Represents a template for generating notifications.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException
from ..value_objects.notification_channel import NotificationChannel


class NotificationTemplate(Entity):
    """
    Represents a template for generating notifications.
    Supports variable substitution for dynamic content.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        name: str = '',
        code: str = '',
        channel: str = NotificationChannel.EMAIL.value,
        subject_template: Optional[str] = None,
        message_template: str = '',
        variables: Optional[Dict[str, str]] = None,
        is_active: bool = True,
        description: Optional[str] = None,
        created_by_id: Optional[uuid.UUID] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.name = name
        self.code = code
        self.channel = channel
        self.subject_template = subject_template
        self.message_template = message_template
        self.variables = variables or {}
        self.is_active = is_active
        self.description = description
        self.created_by_id = created_by_id
    
    def validate(self) -> None:
        """Validate notification template data."""
        if not self.name or len(self.name.strip()) < 3:
            raise ValidationException("Name must be at least 3 characters", field='name')
        
        if not self.code or len(self.code.strip()) < 3:
            raise ValidationException("Code must be at least 3 characters", field='code')
        
        try:
            NotificationChannel.from_string(self.channel)
        except ValueError:
            raise ValidationException(f"Invalid channel: {self.channel}", field='channel')
        
        if not self.message_template or len(self.message_template.strip()) < 10:
            raise ValidationException("Message template must be at least 10 characters", field='message_template')
        
        if self.channel == NotificationChannel.EMAIL.value and not self.subject_template:
            raise ValidationException("Subject template is required for email channel", field='subject_template')
    
    def render_subject(self, data: Dict[str, Any]) -> str:
        """Render the subject template with provided data."""
        if not self.subject_template:
            return ""
        
        return self._render_template(self.subject_template, data)
    
    def render_message(self, data: Dict[str, Any]) -> str:
        """Render the message template with provided data."""
        return self._render_template(self.message_template, data)
    
    def _render_template(self, template: str, data: Dict[str, Any]) -> str:
        """Render a template string with variable substitution."""
        try:
            return template.format(**data)
        except KeyError as e:
            raise ValidationException(f"Missing template variable: {e}")
        except ValueError as e:
            raise ValidationException(f"Template rendering error: {e}")
    
    def activate(self) -> None:
        """Activate the template."""
        self.is_active = True
        self.mark_as_updated()
    
    def deactivate(self) -> None:
        """Deactivate the template."""
        self.is_active = False
        self.mark_as_updated()
    
    def to_dict(self) -> dict:
        """Convert notification template to dictionary representation."""
        data = super().to_dict()
        data.update({
            'name': self.name,
            'code': self.code,
            'channel': self.channel,
            'subject_template': self.subject_template,
            'message_template': self.message_template,
            'variables': self.variables,
            'is_active': self.is_active,
            'description': self.description,
            'created_by_id': str(self.created_by_id) if self.created_by_id else None,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the notification template."""
        return f"NotificationTemplate(id={self._id}, code={self.code}, name={self.name})"
