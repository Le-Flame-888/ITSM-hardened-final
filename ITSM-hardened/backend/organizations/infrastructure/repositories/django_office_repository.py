"""
Django Office Repository Implementation
Django ORM implementation of OfficeRepository interface.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from organizations.domain.repositories.organization_repository import OfficeRepository
from organizations.domain.entities.office import Office
from organizations.infrastructure.models import DjangoOffice


class DjangoOfficeRepository(OfficeRepository):
    """
    Django ORM implementation of OfficeRepository.
    Provides data access operations for Office entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoOffice
    
    def save(self, entity: Office) -> Office:
        """Save an office entity to the database."""
        django_office = self._to_django_model(entity)
        django_office.save()
        return self._to_domain_entity(django_office)
    
    def delete(self, entity: Office) -> None:
        """Delete an office entity from the database."""
        django_office = self._model.objects.get(id=entity.id)
        django_office.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[Office]:
        """Find an office by ID."""
        try:
            django_office = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_office)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[Office]:
        """Find all offices."""
        django_offices = self._model.objects.all()
        return [self._to_domain_entity(o) for o in django_offices]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if an office with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[Office]:
        """Find offices matching the given criteria."""
        django_offices = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(o) for o in django_offices]
    
    def count(self) -> int:
        """Count all offices."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count offices matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_code(self, code: str) -> Optional[Office]:
        """Find an office by code."""
        try:
            django_office = self._model.objects.get(code=code)
            return self._to_domain_entity(django_office)
        except self._model.DoesNotExist:
            return None
    
    def find_by_service(self, service_id: uuid.UUID) -> List[Office]:
        """Find all offices in a service."""
        django_offices = self._model.objects.filter(service_id=service_id)
        return [self._to_domain_entity(o) for o in django_offices]
    
    def _to_django_model(self, entity: Office) -> DjangoOffice:
        """Convert domain entity to Django model."""
        return DjangoOffice(
            id=entity.id,
            service_id=entity.service_id,
            nom=entity.nom,
            code=entity.code,
            capacite=entity.capacite,
            telephone=entity.telephone,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
    
    def _to_domain_entity(self, django_model: DjangoOffice) -> Office:
        """Convert Django model to domain entity."""
        return Office(
            id=django_model.id,
            service_id=django_model.service_id,
            nom=django_model.nom,
            code=django_model.code,
            capacite=django_model.capacite,
            telephone=django_model.telephone,
            created_at=django_model.created_at,
            updated_at=django_model.updated_at,
        )
