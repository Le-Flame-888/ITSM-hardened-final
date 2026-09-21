"""
Django Role Repository Implementation
Django ORM implementation of RoleRepository interface.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from identity.domain.repositories.role_repository import RoleRepository
from identity.domain.entities.role import Role
from identity.infrastructure.models import DjangoRole


class DjangoRoleRepository(RoleRepository):
    """
    Django ORM implementation of RoleRepository.
    Provides data access operations for Role entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoRole
    
    def save(self, entity: Role) -> Role:
        """Save a role entity to the database."""
        django_role = self._to_django_model(entity)
        django_role.save()
        return self._to_domain_entity(django_role)
    
    def delete(self, entity: Role) -> None:
        """Delete a role entity from the database."""
        django_role = self._model.objects.get(id=entity.id)
        django_role.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[Role]:
        """Find a role by ID."""
        try:
            django_role = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_role)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[Role]:
        """Find all roles."""
        django_roles = self._model.objects.all()
        return [self._to_domain_entity(r) for r in django_roles]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if a role with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[Role]:
        """Find roles matching the given criteria."""
        django_roles = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(r) for r in django_roles]
    
    def count(self) -> int:
        """Count all roles."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count roles matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_code(self, code: str) -> Optional[Role]:
        """Find a role by code."""
        try:
            django_role = self._model.objects.get(code=code)
            return self._to_domain_entity(django_role)
        except self._model.DoesNotExist:
            return None
    
    def find_system_roles(self) -> List[Role]:
        """Find all system roles (non-deletable)."""
        django_roles = self._model.objects.filter(is_system_role=True)
        return [self._to_domain_entity(r) for r in django_roles]
    
    def find_custom_roles(self) -> List[Role]:
        """Find all custom roles (deletable)."""
        django_roles = self._model.objects.filter(is_system_role=False)
        return [self._to_domain_entity(r) for r in django_roles]
    
    def _to_django_model(self, entity: Role) -> DjangoRole:
        """Convert domain entity to Django model."""
        return DjangoRole(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            description=entity.description,
            is_system_role=entity.is_system_role,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
    
    def _to_domain_entity(self, django_model: DjangoRole) -> Role:
        """Convert Django model to domain entity."""
        return Role(
            id=django_model.id,
            code=django_model.code,
            name=django_model.name,
            description=django_model.description,
            is_system_role=django_model.is_system_role,
            created_at=django_model.created_at,
            updated_at=django_model.updated_at,
        )
