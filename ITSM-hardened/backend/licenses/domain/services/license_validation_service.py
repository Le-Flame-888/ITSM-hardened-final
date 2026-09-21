"""
License Validation Service
Domain service for validating license data and business rules.
"""

from typing import List, Optional
import uuid
from datetime import datetime
from ..entities.software_license import SoftwareLicense
from ..repositories.software_license_repository import SoftwareLicenseRepository
from ..value_objects.license_type import LicenseType
from ..value_objects.license_status import LicenseStatus
from core.domain.exceptions import ValidationException


class LicenseValidationService:
    """
    Domain service for validating license data and business rules.
    Ensures licenses comply with organizational policies and constraints.
    """
    
    def __init__(self, license_repository: SoftwareLicenseRepository):
        self.license_repository = license_repository
    
    def validate_license(self, license_obj: SoftwareLicense) -> List[str]:
        """
        Validate a software license and return list of errors.
        """
        errors = []
        
        # Basic validation
        try:
            license_obj.validate()
        except ValidationException as e:
            errors.append(str(e))
        
        # Business rule validation
        business_errors = self._validate_business_rules(license_obj)
        errors.extend(business_errors)
        
        return errors
    
    def _validate_business_rules(self, license_obj: SoftwareLicense) -> List[str]:
        """Validate business rules for software licenses."""
        errors = []
        
        # Check for duplicate license keys
        if license_obj.license_key:
            existing_licenses = self.license_repository.find_by_software_name(
                license_obj.software_name
            )
            for existing in existing_licenses:
                if existing.license_key == license_obj.license_key and existing.id != license_obj.id:
                    errors.append(f"License key already exists for {license_obj.software_name}")
        
        # Check cost constraints
        if license_obj.cost and license_obj.cost > 1000000:
            errors.append("License cost exceeds maximum allowed (1,000,000)")
        
        # Check seat constraints
        if license_obj.total_seats > 10000:
            errors.append("Total seats exceed maximum allowed (10,000)")
        
        # Check expiration date constraints
        if license_obj.expiration_date:
            license_type = LicenseType.from_string(license_obj.license_type)
            if not license_type.has_expiration():
                errors.append(
                    f"License type {license_type.value} should not have an expiration date"
                )
        else:
            license_type = LicenseType.from_string(license_obj.license_type)
            if license_type.has_expiration():
                errors.append(
                    f"License type {license_type.value} requires an expiration date"
                )
        
        return errors
    
    def validate_allocation(
        self,
        license_obj: SoftwareLicense,
        asset_id: uuid.UUID
    ) -> List[str]:
        """
        Validate if a license can be allocated to an asset.
        """
        errors = []
        
        # Check if license is active
        if license_obj.status != LicenseStatus.ACTIVE.value:
            errors.append(
                f"Cannot allocate license with status: {license_obj.status}"
            )
        
        # Check if license has available seats
        if not license_obj.has_available_seats():
            errors.append("No available seats for this license")
        
        # Check if license is expired
        if license_obj.is_expired():
            errors.append("Cannot allocate expired license")
        
        # Check if asset already has this license
        asset_allocations = self.license_repository.find_by_asset_id(asset_id)
        for allocation in asset_allocations:
            if allocation.license_id == license_obj.id:
                errors.append("Asset already has this license allocated")
        
        return errors
    
    def validate_renewal(
        self,
        license_obj: SoftwareLicense,
        new_expiration_date: datetime
    ) -> List[str]:
        """
        Validate if a license can be renewed.
        """
        errors = []
        
        # Check if license type requires renewal
        license_type = LicenseType.from_string(license_obj.license_type)
        if not license_type.requires_renewal():
            errors.append(f"License type {license_type.value} does not require renewal")
        
        # Check if new expiration date is in the future
        if new_expiration_date <= datetime.utcnow():
            errors.append("New expiration date must be in the future")
        
        # Check if new expiration date is reasonable
        if license_obj.expiration_date:
            duration_days = (new_expiration_date - datetime.utcnow()).days
            if duration_days > 3650:  # More than 10 years
                errors.append("Renewal period exceeds maximum allowed (10 years)")
        
        return errors
