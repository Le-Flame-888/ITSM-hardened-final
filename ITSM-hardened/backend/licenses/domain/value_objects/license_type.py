"""
License Type Value Object
Represents the type of software license.
"""

from enum import Enum


class LicenseType(Enum):
    """License type enumeration."""
    PERPETUAL = 'perpetual'
    SUBSCRIPTION = 'subscription'
    TRIAL = 'trial'
    OEM = 'oem'
    OPEN_SOURCE = 'open_source'
    FREEMIUM = 'freemium'
    VOLUME = 'volume'
    CONCURRENT = 'concurrent'
    
    CHOICES = [
        (PERPETUAL, 'Perpetual'),
        (SUBSCRIPTION, 'Subscription'),
        (TRIAL, 'Trial'),
        (OEM, 'OEM'),
        (OPEN_SOURCE, 'Open Source'),
        (FREEMIUM, 'Freemium'),
        (VOLUME, 'Volume'),
        (CONCURRENT, 'Concurrent'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'LicenseType':
        """Create LicenseType from string."""
        for license_type in cls:
            if license_type.value == value:
                return license_type
        raise ValueError(f"Invalid license type: {value}")
    
    def requires_renewal(self) -> bool:
        """Check if license type requires renewal."""
        return self in [self.SUBSCRIPTION, self.TRIAL]
    
    def has_expiration(self) -> bool:
        """Check if license type has an expiration date."""
        return self in [self.SUBSCRIPTION, self.TRIAL]
