"""
Organizations Domain Repository Interfaces
Defines repository interfaces for organization domain entities.
"""

from .organization_repository import OrganizationRepository
from .hierarchy_repository import HierarchyRepository

__all__ = [
    'OrganizationRepository',
    'HierarchyRepository',
]
