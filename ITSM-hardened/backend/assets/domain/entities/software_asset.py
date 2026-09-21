"""
Software Asset Entity
Concrete implementation for software assets.
"""

import uuid
from typing import Optional
from datetime import datetime
from core.domain.exceptions import ValidationException
from .asset import Asset


class SoftwareAsset(Asset):
    """
    Concrete implementation for software assets.
    Includes software licenses, applications, etc.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        asset_tag: Optional[str] = None,
        designation: Optional[str] = None,
        nom_logiciel: str = '',
        editeur: str = '',
        version: Optional[str] = None,
        nombre_licences: int = 1,
        date_expiration: Optional[datetime] = None,
        plateforme: Optional[str] = None,
        architecture: Optional[str] = None,
        status: str = Asset.AssetStatus.EN_STOCK,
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
        super().__init__(
            id, asset_tag, designation, Asset.AssetType.SOFTWARE, status,
            category_id, date_achat, fournisseur_id, marche_bc,
            ministry_id, direction_id, service_id, office_id, location_id,
            created_by_id, created_at, updated_at
        )
        
        self.nom_logiciel = nom_logiciel
        self.editeur = editeur
        self.version = version
        self.nombre_licences = nombre_licences
        self.date_expiration = date_expiration
        self.plateforme = plateforme
        self.architecture = architecture
    
    def validate(self) -> None:
        """Validate software asset data."""
        self.validate_common()
        
        if not self.nom_logiciel:
            raise ValidationException("Nom du logiciel is required", field='nom_logiciel')
        
        if not self.editeur:
            raise ValidationException("Éditeur is required", field='editeur')
        
        if self.nombre_licences < 0:
            raise ValidationException("Nombre de licences cannot be negative", field='nombre_licences')
        
        if self.date_expiration and self.date_expiration < datetime.utcnow():
            raise ValidationException("License cannot be expired", field='date_expiration')
    
    def is_license_valid(self) -> bool:
        """Check if license is still valid."""
        if not self.date_expiration:
            return True  # Perpetual license
        return self.date_expiration > datetime.utcnow()
    
    def get_license_status(self) -> str:
        """Get license status."""
        if not self.date_expiration:
            return "Perpetual"
        if self.is_license_valid():
            return "Valid"
        return "Expired"
    
    def to_dict(self) -> dict:
        """Convert software asset to dictionary representation."""
        data = super().to_dict()
        data.update({
            'nom_logiciel': self.nom_logiciel,
            'editeur': self.editeur,
            'version': self.version,
            'nombre_licences': self.nombre_licences,
            'date_expiration': self.date_expiration.isoformat() if self.date_expiration else None,
            'plateforme': self.plateforme,
            'architecture': self.architecture,
            'license_status': self.get_license_status(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the software asset."""
        return f"SoftwareAsset(id={self._id}, nom={self.nom_logiciel}, editeur={self.editeur})"
