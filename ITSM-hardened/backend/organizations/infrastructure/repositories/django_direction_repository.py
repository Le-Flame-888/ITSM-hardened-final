"""
Django Direction Repository Implementation
Django ORM implementation of DirectionRepository interface.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from organizations.domain.repositories.organization_repository import DirectionRepository
from organizations.domain.entities.direction import Direction
from organizations.infrastructure.models import DjangoDirection


class DjangoDirectionRepository(DirectionRepository):
    """
    Django ORM implementation of DirectionRepository.
    Provides data access operations for Direction entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoDirection
    
    def save(self, entity: Direction) -> Direction:
        """Save a direction entity to the database."""
        django_direction = self._to_django_model(entity)
        django_direction.save()
        return self._to_domain_entity(django_direction)
    
    def delete(self, entity: Direction) -> None:
        """Delete a direction entity from the database."""
        django_direction = self._model.objects.get(id=entity.id)
        django_direction.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[Direction]:
        """Find a direction by ID."""
        try:
            django_direction = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_direction)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[Direction]:
        """Find all directions."""
        django_directions = self._model.objects.all()
        return [self._to_domain_entity(d) for d in django_directions]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if a direction with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[Direction]:
        """Find directions matching the given criteria."""
        django_directions = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(d) for d in django_directions]
    
    def count(self) -> int:
        """Count all directions."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count directions matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_code(self, code: str) -> Optional[Direction]:
        """Find a direction by code."""
        try:
            django_direction = self._model.objects.get(code=code)
            return self._to_domain_entity(django_direction)
        except self._model.DoesNotExist:
            return None
    
    def find_by_ministry(self, ministry_id: uuid.UUID) -> List[Direction]:
        """Find all directions in a ministry."""
        django_directions = self._model.objects.filter(ministry_id=ministry_id)
        return [self._to_domain_entity(d) for d in django_directions]
    
    def find_sub_directions(self, direction_id: uuid.UUID) -> List[Direction]:
        """Find all sub-directions of a direction."""
        django_directions = self._model.objects.filter(direction_parent_id=direction_id)
        return [self._to_domain_entity(d) for d in django_directions]
    
    def find_root_directions(self, ministry_id: uuid.UUID) -> List[Direction]:
        """Find all root directions (no parent) in a ministry."""
        django_directions = self._model.objects.filter(
            ministry_id=ministry_id,
            direction_parent_id__isnull=True
        )
        return [self._to_domain_entity(d) for d in django_directions]
    
    def _to_django_model(self, entity: Direction) -> DjangoDirection:
        """Convert domain entity to Django model."""
        return DjangoDirection(
            id=entity.id,
            ministry_id=entity.ministry_id,
            nom=entity.nom,
            code=entity.code,
            direction_parent_id=entity.direction_parent_id,
            responsable=entity.responsable,
            directeur=entity.directeur,
            budget=entity.budget,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
    
    def _to_domain_entity(self, django_model: DjangoDirection) -> Direction:
        """Convert Django model to domain entity."""
        return Direction(
            id=django_model.id,
            ministry_id=django_model.ministry_id,
            nom=django_model.nom,
            code=django_model.code,
            direction_parent_id=django_model.direction_parent_id,
            responsable=django_model.responsable,
            directeur=django_model.directeur,
            budget=django_model.budget,
            created_at=django_model.created_at,
            updated_at=django_model.updated_at,
        )
