"""
Django Permission Repository Implementation
Django ORM implementation of PermissionRepository interface.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from identity.domain.repositories.permission_repository import PermissionRepository
from identity.domain.entities.permission import Permission
from identity.infrastructure.models import DjangoPermission


class DjangoPermissionRepository(PermissionRepository):
    """
    Django ORM implementation of PermissionRepository.
    Provides data access operations for Permission entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoPermission
    
    def save(self, entity: Permission) -> Permission:
        """Save a permission entity to the database."""
        django_permission = self._to_django_model(entity)
        django_permission.save()
        return self._to_domain_entity(django_permission)
    
    def delete(self, entity: Permission) -> None:
        """Delete a permission entity from the database."""
        django_permission = self._model.objects.get(id=entity.id)
        django_permission.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[Permission]:
        """Find a permission by ID."""
        try:
            django_permission = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_permission)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[Permission]:
        """Find all permissions."""
        django_permissions = self._model.objects.all()
        return [self._to_domain_entity(p) for p in django_permissions]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if a permission with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[Permission]:
        """Find permissions matching the given criteria."""
        django_permissions = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(p) for p in django_permissions]
    
    def count(self) -> int:
        """Count all permissions."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count permissions matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_code(self, code: str) -> Optional[Permission]:
        """Find a permission by code."""
        try:
            django_permission = self._model.objects.get(code=code)
            return self._to_domain_entity(django_permission)
        except self._model.DoesNotExist:
            return None
    
    def find_by_resource(self, resource: str) -> List[Permission]:
        """Find all permissions for a specific resource."""
        django_permissions = self._model.objects.filter(resource=resource)
        return [self._to_domain_entity(p) for p in django_permissions]
    
    def find_by_action(self, action: str) -> List[Permission]:
        """Find all permissions for a specific action."""
        django_permissions = self._model.objects.filter(action=action)
        return [self._to_domain_entity(p) for p in django_permissions]
    
    def find_by_resource_and_action(self, resource: str, action: str) -> Optional[Permission]:
        """Find a permission by resource and action."""
        try:
            django_permission = self._model.objects.get(resource=resource, action=action)
            return self._to_domain_entity(django_permission)
        except self._model.DoesNotExist:
            return None
    
    def _to_django_model(self, entity: Permission) -> DjangoPermission:
        """Convert domain entity to Django model."""
        return DjangoPermission(
            id=entity.id,
            code=entity.code,
            resource=entity.resource,
            action=entity.action,
            description=entity.description,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
    
    def _to_domain_entity(self, django_model: DjangoPermission) -> Permission:
        """Convert Django model to domain entity."""
        return Permission(
            id=django_model.id,
            code=django_model.code,
            resource=django_model.resource,
            action=django_model.action,
            description=django_model.description,
            created_at=django_model.created_at,
            updated_at=django_model.updated_at,
        )
