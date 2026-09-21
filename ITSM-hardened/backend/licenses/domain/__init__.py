"""
Licenses Domain Layer
Contains domain entities for software license management.
"""

from .entities.software_license import SoftwareLicense
from .entities.license_allocation import LicenseAllocation
from .value_objects.license_type import LicenseType
from .value_objects.license_status import LicenseStatus

__all__ = [
    'SoftwareLicense',
    'LicenseAllocation',
    'LicenseType',
    'LicenseStatus',
]
