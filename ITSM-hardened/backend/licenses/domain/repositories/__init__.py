"""
Licenses Domain Repositories
"""

from .software_license_repository import SoftwareLicenseRepository
from .license_allocation_repository import LicenseAllocationRepository

__all__ = [
    'SoftwareLicenseRepository',
    'LicenseAllocationRepository',
]
