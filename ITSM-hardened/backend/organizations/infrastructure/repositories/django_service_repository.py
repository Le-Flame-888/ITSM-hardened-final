"""
Django Service Repository Implementation
Django ORM implementation of ServiceRepository interface.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from organizations.domain.repositories.organization_repository import ServiceRepository
from organizations.domain.entities.service import Service
from organizations.infrastructure.models import DjangoService


class DjangoServiceRepository(ServiceRepository):
    """
    Django ORM implementation of ServiceRepository.
    Provides data access operations for Service entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoService
    
    def save(self, entity: Service) -> Service:
        """Save a service entity to the database."""
        django_service = self._to_django_model(entity)
        django_service.save()
        return self._to_domain_entity(django_service)
    
    def delete(self, entity: Service) -> None:
        """Delete a service entity from the database."""
        django_service = self._model.objects.get(id=entity.id)
        django_service.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[Service]:
        """Find a service by ID."""
        try:
            django_service = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_service)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[Service]:
        """Find all services."""
        django_services = self._model.objects.all()
        return [self._to_domain_entity(s) for s in django_services]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if a service with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[Service]:
        """Find services matching the given criteria."""
        django_services = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(s) for s in django_services]
    
    def count(self) -> int:
        """Count all services."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count services matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_code(self, code: str) -> Optional[Service]:
        """Find a service by code."""
        try:
            django_service = self._model.objects.get(code=code)
            return self._to_domain_entity(django_service)
        except self._model.DoesNotExist:
            return None
    
    def find_by_direction(self, direction_id: uuid.UUID) -> List[Service]:
        """Find all services in a direction."""
        django_services = self._model.objects.filter(direction_id=direction_id)
        return [self._to_domain_entity(s) for s in django_services]
    
    def _to_django_model(self, entity: Service) -> DjangoService:
        """Convert domain entity to Django model."""
        return DjangoService(
            id=entity.id,
            direction_id=entity.direction_id,
            nom=entity.nom,
            code=entity.code,
            chef=entity.chef,
            description=entity.description,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
    
    def _to_domain_entity(self, django_model: DjangoService) -> Service:
        """Convert Django model to domain entity."""
        return Service(
            id=django_model.id,
            direction_id=django_model.direction_id,
            nom=django_model.nom,
            code=django_model.code,
            chef=django_model.chef,
            description=django_model.description,
            created_at=django_model.created_at,
            updated_at=django_model.updated_at,
        )
