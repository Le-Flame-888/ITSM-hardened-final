"""
Create User Command
Command for creating a new user.
"""

import uuid
from typing import Optional
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException
from identity.domain.entities.user import User


class CreateUserCommand(BaseCommand):
    """
    Command for creating a new user.
    """
    
    def __init__(
        self,
        email: str,
        nom: str,
        prenom: str,
        role: str = User.Role.EMPLOYEE,
        username: Optional[str] = None,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None,
        created_by: Optional[uuid.UUID] = None
    ):
        super().__init__()
        self.email = email
        self.nom = nom
        self.prenom = prenom
        self.role = role
        self.username = username
        self.ministry_id = ministry_id
        self.direction_id = direction_id
        self.service_id = service_id
        self.office_id = office_id
        self.created_by = created_by
    
    def validate(self) -> None:
        """Validate the create user command."""
        if not self.email:
            raise ValidationException("Email is required", field='email')
        
        if not self.nom:
            raise ValidationException("Nom is required", field='nom')
        
        if not self.prenom:
            raise ValidationException("Prénom is required", field='prenom')
        
        if self.role not in [r[0] for r in User.Role.CHOICES]:
            raise ValidationException(f"Invalid role: {self.role}", field='role')
