"""
Django Location Repository Implementation
Django ORM implementation of LocationRepository interface.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from organizations.domain.repositories.organization_repository import LocationRepository
from organizations.domain.entities.location import Location
from organizations.infrastructure.models import DjangoLocation


class DjangoLocationRepository(LocationRepository):
    """
    Django ORM implementation of LocationRepository.
    Provides data access operations for Location entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoLocation
    
    def save(self, entity: Location) -> Location:
        """Save a location entity to the database."""
        django_location = self._to_django_model(entity)
        django_location.save()
        return self._to_domain_entity(django_location)
    
    def delete(self, entity: Location) -> None:
        """Delete a location entity from the database."""
        django_location = self._model.objects.get(id=entity.id)
        django_location.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[Location]:
        """Find a location by ID."""
        try:
            django_location = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_location)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[Location]:
        """Find all locations."""
        django_locations = self._model.objects.all()
        return [self._to_domain_entity(l) for l in django_locations]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if a location with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[Location]:
        """Find locations matching the given criteria."""
        django_locations = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(l) for l in django_locations]
    
    def count(self) -> int:
        """Count all locations."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count locations matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_office(self, office_id: uuid.UUID) -> List[Location]:
        """Find all locations in an office."""
        django_locations = self._model.objects.filter(office_id=office_id)
        return [self._to_domain_entity(l) for l in django_locations]
    
    def find_by_city(self, ville: str) -> List[Location]:
        """Find all locations in a city."""
        django_locations = self._model.objects.filter(ville__icontains=ville)
        return [self._to_domain_entity(l) for l in django_locations]
    
    def _to_django_model(self, entity: Location) -> DjangoLocation:
        """Convert domain entity to Django model."""
        return DjangoLocation(
            id=entity.id,
            office_id=entity.office_id,
            nom=entity.nom,
            batiment=entity.batiment,
            etage=entity.etage,
            salle=entity.salle,
            adresse=entity.adresse,
            code_postal=entity.code_postal,
            ville=entity.ville,
            coordonnees_gps=entity.coordonnees_gps,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
    
    def _to_domain_entity(self, django_model: DjangoLocation) -> Location:
        """Convert Django model to domain entity."""
        return Location(
            id=django_model.id,
            office_id=django_model.office_id,
            nom=django_model.nom,
            batiment=django_model.batiment,
            etage=django_model.etage,
            salle=django_model.salle,
            adresse=django_model.adresse,
            code_postal=django_model.code_postal,
            ville=django_model.ville,
            coordonnees_gps=django_model.coordonnees_gps,
            created_at=django_model.created_at,
            updated_at=django_model.updated_at,
        )
