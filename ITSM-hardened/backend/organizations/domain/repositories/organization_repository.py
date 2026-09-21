"""
Organization Repository Interface
Defines the contract for organization entity data access operations.
"""

import uuid
from typing import List, Optional
from core.infrastructure.persistence.base_repository import Repository
from organizations.domain.entities.ministry import Ministry
from organizations.domain.entities.direction import Direction
from organizations.domain.entities.service import Service
from organizations.domain.entities.office import Office
from organizations.domain.entities.location import Location


class OrganizationRepository(Repository):
    """
    Base repository interface for organization entities.
    """
    
    pass


class MinistryRepository(OrganizationRepository[Ministry]):
    """Repository interface for Ministry entity."""
    
    def find_by_code(self, code: str) -> Optional[Ministry]:
        """Find a ministry by code."""
        pass


class DirectionRepository(OrganizationRepository[Direction]):
    """Repository interface for Direction entity."""
    
    def find_by_code(self, code: str) -> Optional[Direction]:
        """Find a direction by code."""
        pass
    
    def find_by_ministry(self, ministry_id: uuid.UUID) -> List[Direction]:
        """Find all directions in a ministry."""
        pass
    
    def find_sub_directions(self, direction_id: uuid.UUID) -> List[Direction]:
        """Find all sub-directions of a direction."""
        pass
    
    def find_root_directions(self, ministry_id: uuid.UUID) -> List[Direction]:
        """Find all root directions (no parent) in a ministry."""
        pass


class ServiceRepository(OrganizationRepository[Service]):
    """Repository interface for Service entity."""
    
    def find_by_code(self, code: str) -> Optional[Service]:
        """Find a service by code."""
        pass
    
    def find_by_direction(self, direction_id: uuid.UUID) -> List[Service]:
        """Find all services in a direction."""
        pass


class OfficeRepository(OrganizationRepository[Office]):
    """Repository interface for Office entity."""
    
    def find_by_code(self, code: str) -> Optional[Office]:
        """Find an office by code."""
        pass
    
    def find_by_service(self, service_id: uuid.UUID) -> List[Office]:
        """Find all offices in a service."""
        pass


class LocationRepository(OrganizationRepository[Location]):
    """Repository interface for Location entity."""
    
    def find_by_office(self, office_id: uuid.UUID) -> List[Location]:
        """Find all locations in an office."""
        pass
    
    def find_by_city(self, ville: str) -> List[Location]:
        """Find all locations in a city."""
        pass
