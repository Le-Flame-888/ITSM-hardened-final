"""
Asset Entity (Abstract)
Abstract base entity for all asset types.
"""

import uuid
from typing import Optional
from datetime import datetime
from abc import ABC, abstractmethod
from core.domain.entities import AggregateRoot
from core.domain.exceptions import ValidationException


class Asset(AggregateRoot, ABC):
    """
    Abstract base entity for all asset types.
    Contains common attributes for hardware, software, VMs, SSL certificates, cloud resources, and subscriptions.
    """
    
    class AssetType:
        HARDWARE = 'hardware'
        SOFTWARE = 'software'
        VIRTUAL_MACHINE = 'virtual_machine'
        SSL_CERTIFICATE = 'ssl_certificate'
        CLOUD_RESOURCE = 'cloud_resource'
        SUBSCRIPTION = 'subscription'
        
        CHOICES = [
            (HARDWARE, 'Hardware Asset'),
            (SOFTWARE, 'Software Asset'),
            (VIRTUAL_MACHINE, 'Virtual Machine'),
            (SSL_CERTIFICATE, 'SSL Certificate'),
            (CLOUD_RESOURCE, 'Cloud Resource'),
            (SUBSCRIPTION, 'Subscription'),
        ]
    
    class AssetStatus:
        EN_STOCK = 'en_stock'
        ATTRIBUE = 'attribue'
        EN_PANNE = 'en_panne'
        EN_REPARATION = 'en_reparation'
        HORS_SERVICE = 'hors_service'
        REFORME = 'reforme'
        PERDU = 'perdu'
        VOLE = 'vole'
        
        CHOICES = [
            (EN_STOCK, 'En stock'),
            (ATTRIBUE, 'Attribué'),
            (EN_PANNE, 'En panne'),
            (EN_REPARATION, 'En réparation'),
            (HORS_SERVICE, 'Hors service'),
            (REFORME, 'Réformé'),
            (PERDU, 'Perdu'),
            (VOLE, 'Volé'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        asset_tag: Optional[str] = None,
        designation: Optional[str] = None,
        asset_type: str = AssetType.HARDWARE,
        status: str = AssetStatus.EN_STOCK,
        category_id: Optional[uuid.UUID] = None,
        date_achat: Optional[datetime] = None,
        fournisseur_id: Optional[uuid.UUID] = None,
        marche_bc: Optional[str] = None,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None,
        location_id: Optional[uuid.UUID] = None,
        created_by_id: Optional[uuid.UUID] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.asset_tag = asset_tag
        self.designation = designation
        self.asset_type = asset_type
        self.status = status
        self.category_id = category_id
        self.date_achat = date_achat
        self.fournisseur_id = fournisseur_id
        self.marche_bc = marche_bc
        self.ministry_id = ministry_id
        self.direction_id = direction_id
        self.service_id = service_id
        self.office_id = office_id
        self.location_id = location_id
        self.created_by_id = created_by_id
    
    @abstractmethod
    def validate(self) -> None:
        """Validate asset data. Must be implemented by subclasses."""
        pass
    
    def validate_common(self) -> None:
        """Validate common asset attributes."""
        if self.asset_type not in [t[0] for t in self.AssetType.CHOICES]:
            raise ValidationException(f"Invalid asset type: {self.asset_type}", field='asset_type')
        
        if self.status not in [s[0] for s in self.AssetStatus.CHOICES]:
            raise ValidationException(f"Invalid status: {self.status}", field='status')
    
    def can_be_assigned(self) -> bool:
        """Check if asset can be assigned."""
        return self.status in [
            self.AssetStatus.EN_STOCK,
            self.AssetStatus.ATTRIBUE,
        ]
    
    def can_be_retired(self) -> bool:
        """Check if asset can be retired."""
        return self.status not in [self.AssetStatus.REFORME]
    
    def retire(self) -> None:
        """Retire the asset."""
        self.status = self.AssetStatus.REFORME
        self.mark_as_updated()
    
    def to_dict(self) -> dict:
        """Convert asset to dictionary representation."""
        data = super().to_dict()
        data.update({
            'asset_tag': self.asset_tag,
            'designation': self.designation,
            'asset_type': self.asset_type,
            'status': self.status,
            'category_id': str(self.category_id) if self.category_id else None,
            'date_achat': self.date_achat.isoformat() if self.date_achat else None,
            'fournisseur_id': str(self.fournisseur_id) if self.fournisseur_id else None,
            'marche_bc': self.marche_bc,
            'ministry_id': str(self.ministry_id) if self.ministry_id else None,
            'direction_id': str(self.direction_id) if self.direction_id else None,
            'service_id': str(self.service_id) if self.service_id else None,
            'office_id': str(self.office_id) if self.office_id else None,
            'location_id': str(self.location_id) if self.location_id else None,
            'created_by_id': str(self.created_by_id) if self.created_by_id else None,
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the asset."""
        return f"Asset(id={self._id}, type={self.asset_type}, status={self.status})"
