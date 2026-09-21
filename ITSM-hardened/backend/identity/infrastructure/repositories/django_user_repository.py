"""
Django User Repository Implementation
Django ORM implementation of UserRepository interface.
"""

import uuid
from typing import List, Optional
from django.db.models import Q
from core.infrastructure.persistence.base_repository import Repository
from identity.domain.repositories.user_repository import UserRepository
from identity.domain.entities.user import User
from identity.infrastructure.models import DjangoUser


class DjangoUserRepository(UserRepository):
    """
    Django ORM implementation of UserRepository.
    Provides data access operations for User entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoUser
    
    def save(self, entity: User) -> User:
        """Save a user entity to the database."""
        django_user = self._to_django_model(entity)
        django_user.save()
        return self._to_domain_entity(django_user)
    
    def delete(self, entity: User) -> None:
        """Delete a user entity from the database."""
        django_user = self._model.objects.get(id=entity.id)
        django_user.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[User]:
        """Find a user by ID."""
        try:
            django_user = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_user)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[User]:
        """Find all users."""
        django_users = self._model.objects.all()
        return [self._to_domain_entity(u) for u in django_users]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if a user with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[User]:
        """Find users matching the given criteria."""
        django_users = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(u) for u in django_users]
    
    def count(self) -> int:
        """Count all users."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count users matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_email(self, email: str) -> Optional[User]:
        """Find a user by email address."""
        try:
            django_user = self._model.objects.get(email=email)
            return self._to_domain_entity(django_user)
        except self._model.DoesNotExist:
            return None
    
    def find_by_username(self, username: str) -> Optional[User]:
        """Find a user by username."""
        try:
            django_user = self._model.objects.get(username=username)
            return self._to_domain_entity(django_user)
        except self._model.DoesNotExist:
            return None
    
    def find_by_role(self, role: str) -> List[User]:
        """Find all users with a specific role."""
        django_users = self._model.objects.filter(role=role)
        return [self._to_domain_entity(u) for u in django_users]
    
    def find_by_organization(
        self,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None
    ) -> List[User]:
        """Find users by organization hierarchy."""
        query = Q()
        if ministry_id:
            query &= Q(ministry_id=ministry_id)
        if direction_id:
            query &= Q(direction_id=direction_id)
        if service_id:
            query &= Q(service_id=service_id)
        if office_id:
            query &= Q(office_id=office_id)
        
        django_users = self._model.objects.filter(query)
        return [self._to_domain_entity(u) for u in django_users]
    
    def find_active_users(self) -> List[User]:
        """Find all active users."""
        django_users = self._model.objects.filter(is_active=True)
        return [self._to_domain_entity(u) for u in django_users]
    
    def find_locked_users(self) -> List[User]:
        """Find all locked users."""
        django_users = self._model.objects.filter(is_locked=True)
        return [self._to_domain_entity(u) for u in django_users]
    
    def find_users_with_mfa_enabled(self) -> List[User]:
        """Find all users with MFA enabled."""
        django_users = self._model.objects.filter(mfa_enabled=True)
        return [self._to_domain_entity(u) for u in django_users]
    
    def find_users_expiring_licenses(self, days: int = 30) -> List[User]:
        """Find users with license alerts enabled."""
        django_users = self._model.objects.filter(
            licence_alerts=True,
            is_active=True
        )
        return [self._to_domain_entity(u) for u in django_users]
    
    def find_users_expiring_warranties(self, days: int = 30) -> List[User]:
        """Find users with warranty alerts enabled."""
        django_users = self._model.objects.filter(
            warranty_alerts=True,
            is_active=True
        )
        return [self._to_domain_entity(u) for u in django_users]
    
    def _to_django_model(self, entity: User) -> DjangoUser:
        """Convert domain entity to Django model."""
        return DjangoUser(
            id=entity.id,
            email=entity.email,
            nom=entity.nom,
            prenom=entity.prenom,
            role=entity.role,
            username=entity.username,
            ministry_id=entity.ministry_id,
            direction_id=entity.direction_id,
            service_id=entity.service_id,
            office_id=entity.office_id,
            mfa_enabled=entity.mfa_enabled,
            mfa_secret=entity.mfa_secret,
            mfa_backup_codes=entity.mfa_backup_codes,
            email_notifications=entity.email_notifications,
            warranty_alerts=entity.warranty_alerts,
            licence_alerts=entity.licence_alerts,
            audit_alerts=entity.audit_alerts,
            is_active=entity.is_active,
            is_locked=entity.is_locked,
            failed_login_attempts=entity.failed_login_attempts,
            last_login=entity.last_login,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
    
    def _to_domain_entity(self, django_model: DjangoUser) -> User:
        """Convert Django model to domain entity."""
        return User(
            id=django_model.id,
            email=django_model.email,
            nom=django_model.nom,
            prenom=django_model.prenom,
            role=django_model.role,
            username=django_model.username,
            ministry_id=django_model.ministry_id,
            direction_id=django_model.direction_id,
            service_id=django_model.service_id,
            office_id=django_model.office_id,
            mfa_enabled=django_model.mfa_enabled,
            mfa_secret=django_model.mfa_secret,
            mfa_backup_codes=django_model.mfa_backup_codes,
            email_notifications=django_model.email_notifications,
            warranty_alerts=django_model.warranty_alerts,
            licence_alerts=django_model.licence_alerts,
            audit_alerts=django_model.audit_alerts,
            is_active=django_model.is_active,
            is_locked=django_model.is_locked,
            failed_login_attempts=django_model.failed_login_attempts,
            last_login=django_model.last_login,
            created_at=django_model.created_at,
            updated_at=django_model.updated_at,
        )
