"""
Django Ministry Repository Implementation
Django ORM implementation of MinistryRepository interface.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from organizations.domain.repositories.organization_repository import MinistryRepository
from organizations.domain.entities.ministry import Ministry
from organizations.infrastructure.models import DjangoMinistry


class DjangoMinistryRepository(MinistryRepository):
    """
    Django ORM implementation of MinistryRepository.
    Provides data access operations for Ministry entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoMinistry
    
    def save(self, entity: Ministry) -> Ministry:
        """Save a ministry entity to the database."""
        django_ministry = self._to_django_model(entity)
        django_ministry.save()
        return self._to_domain_entity(django_ministry)
    
    def delete(self, entity: Ministry) -> None:
        """Delete a ministry entity from the database."""
        django_ministry = self._model.objects.get(id=entity.id)
        django_ministry.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[Ministry]:
        """Find a ministry by ID."""
        try:
            django_ministry = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_ministry)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[Ministry]:
        """Find all ministries."""
        django_ministries = self._model.objects.all()
        return [self._to_domain_entity(m) for m in django_ministries]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if a ministry with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[Ministry]:
        """Find ministries matching the given criteria."""
        django_ministries = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(m) for m in django_ministries]
    
    def count(self) -> int:
        """Count all ministries."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count ministries matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_code(self, code: str) -> Optional[Ministry]:
        """Find a ministry by code."""
        try:
            django_ministry = self._model.objects.get(code=code)
            return self._to_domain_entity(django_ministry)
        except self._model.DoesNotExist:
            return None
    
    def _to_django_model(self, entity: Ministry) -> DjangoMinistry:
        """Convert domain entity to Django model."""
        return DjangoMinistry(
            id=entity.id,
            nom=entity.nom,
            code=entity.code,
            adresse=entity.adresse,
            telephone=entity.telephone,
            email=entity.email,
            ministre=entity.ministre,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
    
    def _to_domain_entity(self, django_model: DjangoMinistry) -> Ministry:
        """Convert Django model to domain entity."""
        return Ministry(
            id=django_model.id,
            nom=django_model.nom,
            code=django_model.code,
            adresse=django_model.adresse,
            telephone=django_model.telephone,
            email=django_model.email,
            ministre=django_model.ministre,
            created_at=django_model.created_at,
            updated_at=django_model.updated_at,
        )
