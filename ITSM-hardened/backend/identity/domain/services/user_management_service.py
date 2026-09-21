"""
User Management Service
Domain service for user management operations.
"""

import uuid
from typing import List, Optional
from core.domain.exceptions import ValidationException, BusinessRuleException
from identity.domain.entities.user import User
from identity.domain.events.user_created import UserCreated
from identity.domain.events.user_updated import UserUpdated
from identity.domain.repositories.user_repository import UserRepository


class UserManagementService:
    """
    Domain service for user management operations.
    Handles user creation, updates, and lifecycle management.
    """
    
    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository
    
    def create_user(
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
    ) -> User:
        """
        Create a new user.
        """
        # Check if email already exists
        existing_user = self._user_repository.find_by_email(email)
        if existing_user:
            raise ValidationException("User with this email already exists", field='email')
        
        # Check if username already exists
        if username:
            existing_user = self._user_repository.find_by_username(username)
            if existing_user:
                raise ValidationException("Username already exists", field='username')
        
        user = User(
            email=email,
            nom=nom,
            prenom=prenom,
            role=role,
            username=username,
            ministry_id=ministry_id,
            direction_id=direction_id,
            service_id=service_id,
            office_id=office_id,
        )
        
        user.validate()
        
        saved_user = self._user_repository.save(user)
        
        # Raise domain event
        event = UserCreated(
            aggregate_id=saved_user.id,
            user_email=saved_user.email,
            user_role=saved_user.role,
            created_by=created_by or saved_user.id
        )
        saved_user.add_domain_event(event)
        
        return saved_user
    
    def update_user(
        self,
        user_id: uuid.UUID,
        updated_by: uuid.UUID,
        **kwargs
    ) -> User:
        """
        Update an existing user.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        # Track updated fields for event
        updated_fields = {}
        
        for field, value in kwargs.items():
            if hasattr(user, field) and getattr(user, field) != value:
                setattr(user, field, value)
                updated_fields[field] = value
        
        if not updated_fields:
            return user
        
        user.validate()
        user.mark_as_updated()
        
        saved_user = self._user_repository.save(user)
        
        # Raise domain event
        event = UserUpdated(
            aggregate_id=saved_user.id,
            updated_fields=updated_fields,
            updated_by=updated_by
        )
        saved_user.add_domain_event(event)
        
        return saved_user
    
    def deactivate_user(self, user_id: uuid.UUID, deactivated_by: uuid.UUID) -> User:
        """
        Deactivate a user account.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        if not user.is_active:
            raise BusinessRuleException("User is already inactive", rule_name="user_already_inactive")
        
        user.is_active = False
        user.mark_as_updated()
        
        saved_user = self._user_repository.save(user)
        
        # Raise domain event
        event = UserUpdated(
            aggregate_id=saved_user.id,
            updated_fields={'is_active': False},
            updated_by=deactivated_by
        )
        saved_user.add_domain_event(event)
        
        return saved_user
    
    def activate_user(self, user_id: uuid.UUID, activated_by: uuid.UUID) -> User:
        """
        Activate a user account.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        if user.is_active:
            raise BusinessRuleException("User is already active", rule_name="user_already_active")
        
        user.is_active = True
        user.mark_as_updated()
        
        saved_user = self._user_repository.save(user)
        
        # Raise domain event
        event = UserUpdated(
            aggregate_id=saved_user.id,
            updated_fields={'is_active': True},
            updated_by=activated_by
        )
        saved_user.add_domain_event(event)
        
        return saved_user
    
    def update_notification_preferences(
        self,
        user_id: uuid.UUID,
        email_notifications: Optional[bool] = None,
        warranty_alerts: Optional[bool] = None,
        licence_alerts: Optional[bool] = None,
        audit_alerts: Optional[bool] = None
    ) -> User:
        """
        Update a user's notification preferences.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        updated_fields = {}
        
        if email_notifications is not None:
            user.email_notifications = email_notifications
            updated_fields['email_notifications'] = email_notifications
        
        if warranty_alerts is not None:
            user.warranty_alerts = warranty_alerts
            updated_fields['warranty_alerts'] = warranty_alerts
        
        if licence_alerts is not None:
            user.licence_alerts = licence_alerts
            updated_fields['licence_alerts'] = licence_alerts
        
        if audit_alerts is not None:
            user.audit_alerts = audit_alerts
            updated_fields['audit_alerts'] = audit_alerts
        
        if updated_fields:
            user.mark_as_updated()
            saved_user = self._user_repository.save(user)
            return saved_user
        
        return user
    
    def update_organization(
        self,
        user_id: uuid.UUID,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None,
        location_id: Optional[uuid.UUID] = None
    ) -> User:
        """
        Update a user's organization assignment.
        """
        user = self._user_repository.find_by_id(user_id)
        
        if not user:
            raise ValidationException("User not found")
        
        updated_fields = {}
        
        if ministry_id is not None:
            user.ministry_id = ministry_id
            updated_fields['ministry_id'] = str(ministry_id)
        
        if direction_id is not None:
            user.direction_id = direction_id
            updated_fields['direction_id'] = str(direction_id)
        
        if service_id is not None:
            user.service_id = service_id
            updated_fields['service_id'] = str(service_id)
        
        if office_id is not None:
            user.office_id = office_id
            updated_fields['office_id'] = str(office_id)
        
        if location_id is not None:
            user.location_id = location_id
            updated_fields['location_id'] = str(location_id)
        
        if updated_fields:
            user.mark_as_updated()
            saved_user = self._user_repository.save(user)
            return saved_user
        
        return user
    
    def get_users_by_organization(
        self,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None
    ) -> List[User]:
        """
        Get all users in a specific level of the organization hierarchy.
        """
        return self._user_repository.find_by_organization(
            ministry_id, direction_id, service_id, office_id
        )
