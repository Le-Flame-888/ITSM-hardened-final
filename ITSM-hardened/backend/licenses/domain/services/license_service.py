"""
License Service
Domain service for software license management.
"""

from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from ..entities.software_license import SoftwareLicense
from ..entities.license_allocation import LicenseAllocation
from ..repositories.software_license_repository import SoftwareLicenseRepository
from ..repositories.license_allocation_repository import LicenseAllocationRepository
from ..value_objects.license_type import LicenseType
from ..value_objects.license_status import LicenseStatus
from core.domain.exceptions import ValidationException


class LicenseService:
    """
    Domain service for software license management.
    Handles business logic for creating, allocating, deallocating,
    renewing, and managing software licenses.
    """
    
    def __init__(
        self,
        license_repository: SoftwareLicenseRepository,
        allocation_repository: LicenseAllocationRepository
    ):
        self.license_repository = license_repository
        self.allocation_repository = allocation_repository
    
    def create_license(
        self,
        software_name: str,
        publisher: str,
        license_key: Optional[str] = None,
        version: Optional[str] = None,
        license_type: str = LicenseType.PERPETUAL.value,
        total_seats: int = 1,
        purchase_date: Optional[datetime] = None,
        expiration_date: Optional[datetime] = None,
        cost: Optional[float] = None,
        currency: str = 'USD',
        support_level: Optional[str] = None,
        notes: Optional[str] = None,
        purchased_by_id: Optional[uuid.UUID] = None
    ) -> SoftwareLicense:
        """
        Create a new software license.
        """
        license_obj = SoftwareLicense(
            license_key=license_key,
            software_name=software_name,
            publisher=publisher,
            version=version,
            license_type=license_type,
            status=LicenseStatus.ACTIVE.value,
            total_seats=total_seats,
            used_seats=0,
            purchase_date=purchase_date,
            expiration_date=expiration_date,
            cost=cost,
            currency=currency,
            support_level=support_level,
            notes=notes,
            purchased_by_id=purchased_by_id
        )
        license_obj.validate()
        
        return self.license_repository.save(license_obj)
    
    def allocate_license(
        self,
        license_id: uuid.UUID,
        asset_id: uuid.UUID,
        allocated_by_id: Optional[uuid.UUID] = None,
        notes: Optional[str] = None
    ) -> LicenseAllocation:
        """
        Allocate a license seat to an asset.
        """
        license_obj = self.license_repository.find_by_id(license_id)
        if not license_obj:
            raise ValidationException(f"License not found: {license_id}")
        
        # Allocate seat
        license_obj.allocate_seat(asset_id)
        self.license_repository.save(license_obj)
        
        # Create allocation record
        allocation = LicenseAllocation(
            license_id=license_id,
            asset_id=asset_id,
            allocated_by_id=allocated_by_id,
            notes=notes
        )
        allocation.validate()
        
        return self.allocation_repository.save(allocation)
    
    def deallocate_license(
        self,
        allocation_id: uuid.UUID,
        deallocated_by_id: uuid.UUID,
        notes: Optional[str] = None
    ) -> LicenseAllocation:
        """
        Deallocate a license seat from an asset.
        """
        allocation = self.allocation_repository.find_by_id(allocation_id)
        if not allocation:
            raise ValidationException(f"License allocation not found: {allocation_id}")
        
        # Deallocate seat from license
        license_obj = self.license_repository.find_by_id(allocation.license_id)
        if license_obj:
            license_obj.deallocate_seat()
            self.license_repository.save(license_obj)
        
        # Update allocation record
        allocation.deallocate(deallocated_by_id, notes)
        return self.allocation_repository.save(allocation)
    
    def expire_license(self, license_id: uuid.UUID) -> SoftwareLicense:
        """
        Mark a license as expired.
        """
        license_obj = self.license_repository.find_by_id(license_id)
        if not license_obj:
            raise ValidationException(f"License not found: {license_id}")
        
        license_obj.expire()
        return self.license_repository.save(license_obj)
    
    def suspend_license(
        self,
        license_id: uuid.UUID,
        reason: Optional[str] = None
    ) -> SoftwareLicense:
        """
        Suspend a license.
        """
        license_obj = self.license_repository.find_by_id(license_id)
        if not license_obj:
            raise ValidationException(f"License not found: {license_id}")
        
        license_obj.suspend(reason)
        return self.license_repository.save(license_obj)
    
    def activate_license(self, license_id: uuid.UUID) -> SoftwareLicense:
        """
        Activate a suspended license.
        """
        license_obj = self.license_repository.find_by_id(license_id)
        if not license_obj:
            raise ValidationException(f"License not found: {license_id}")
        
        license_obj.activate()
        return self.license_repository.save(license_obj)
    
    def revoke_license(
        self,
        license_id: uuid.UUID,
        reason: Optional[str] = None
    ) -> SoftwareLicense:
        """
        Revoke a license.
        """
        license_obj = self.license_repository.find_by_id(license_id)
        if not license_obj:
            raise ValidationException(f"License not found: {license_id}")
        
        license_obj.revoke(reason)
        return self.license_repository.save(license_obj)
    
    def renew_license(
        self,
        license_id: uuid.UUID,
        new_expiration_date: datetime
    ) -> SoftwareLicense:
        """
        Renew a license.
        """
        license_obj = self.license_repository.find_by_id(license_id)
        if not license_obj:
            raise ValidationException(f"License not found: {license_id}")
        
        license_obj.renew(new_expiration_date)
        return self.license_repository.save(license_obj)
    
    def get_license_allocations(self, license_id: uuid.UUID) -> List[LicenseAllocation]:
        """
        Get all allocations for a license.
        """
        return self.allocation_repository.find_by_license_id(license_id)
    
    def get_asset_licenses(self, asset_id: uuid.UUID) -> List[LicenseAllocation]:
        """
        Get all license allocations for an asset.
        """
        return self.allocation_repository.find_by_asset_id(asset_id)
    
    def get_expiring_licenses(self, days: int = 30) -> List[SoftwareLicense]:
        """
        Get licenses expiring soon.
        """
        return self.license_repository.find_expiring_soon(days)
    
    def get_expired_licenses(self) -> List[SoftwareLicense]:
        """
        Get expired licenses.
        """
        return self.license_repository.find_expired()
    
    def get_licenses_with_available_seats(self) -> List[SoftwareLicense]:
        """
        Get licenses with available seats.
        """
        return self.license_repository.find_with_available_seats()
    
    def get_license_statistics(self) -> Dict[str, Any]:
        """
        Get license statistics.
        """
        total = self.license_repository.count()
        active = self.license_repository.count_by_status(LicenseStatus.ACTIVE.value)
        expired = self.license_repository.count_by_status(LicenseStatus.EXPIRED.value)
        suspended = self.license_repository.count_by_status(LicenseStatus.SUSPENDED.value)
        revoked = self.license_repository.count_by_status(LicenseStatus.REVOKED.value)
        pending = self.license_repository.count_by_status(LicenseStatus.PENDING.value)
        
        perpetual = self.license_repository.count_by_type(LicenseType.PERPETUAL.value)
        subscription = self.license_repository.count_by_type(LicenseType.SUBSCRIPTION.value)
        trial = self.license_repository.count_by_type(LicenseType.TRIAL.value)
        
        expiring_soon = len(self.get_expiring_licenses(30))
        
        return {
            'total': total,
            'by_status': {
                'active': active,
                'expired': expired,
                'suspended': suspended,
                'revoked': revoked,
                'pending': pending,
            },
            'by_type': {
                'perpetual': perpetual,
                'subscription': subscription,
                'trial': trial,
            },
            'expiring_soon': expiring_soon,
            'compliance_rate': (active / total * 100) if total > 0 else 0
        }
