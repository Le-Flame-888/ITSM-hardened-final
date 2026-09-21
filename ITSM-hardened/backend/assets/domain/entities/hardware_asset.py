"""
Hardware Asset Entity
Concrete implementation for physical hardware assets.
"""

import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from core.domain.exceptions import ValidationException
from .asset import Asset


class HardwareAsset(Asset):
    """
    Concrete implementation for physical hardware assets.
    Includes PCs, servers, printers, scanners, routers, switches, etc.
    """
    
    class HardwareType:
        PC = 'pc'
        SERVEUR = 'serveur'
        IMPRIMANTE = 'imprimante'
        SCANNER = 'scanner'
        ROUTEUR = 'routeur'
        SWITCH = 'switch'
        AUTRE = 'autre'
        
        CHOICES = [
            (PC, 'Ordinateur'),
            (SERVEUR, 'Serveur'),
            (IMPRIMANTE, 'Imprimante'),
            (SCANNER, 'Scanner'),
            (ROUTEUR, 'Routeur'),
            (SWITCH, 'Switch'),
            (AUTRE, 'Autre'),
        ]
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        asset_tag: Optional[str] = None,
        designation: Optional[str] = None,
        hardware_type: str = HardwareType.PC,
        marque: str = '',
        modele: str = '',
        numero_serie: str = '',
        numero_inventaire: Optional[str] = None,
        status: str = Asset.AssetStatus.EN_STOCK,
        category_id: Optional[uuid.UUID] = None,
        fin_garantie: Optional[datetime] = None,
        specifications: Optional[Dict[str, Any]] = None,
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
            id, asset_tag, designation, Asset.AssetType.HARDWARE, status,
            category_id, date_achat, fournisseur_id, marche_bc,
            ministry_id, direction_id, service_id, office_id, location_id,
            created_by_id, created_at, updated_at
        )
        
        self.hardware_type = hardware_type
        self.marque = marque
        self.modele = modele
        self.numero_serie = numero_serie
        self.numero_inventaire = numero_inventaire
        self.fin_garantie = fin_garantie
        self.specifications = specifications or {}
    
    def validate(self) -> None:
        """Validate hardware asset data."""
        self.validate_common()
        
        if not self.marque:
            raise ValidationException("Marque is required", field='marque')
        
        if not self.modele:
            raise ValidationException("Modèle is required", field='modele')
        
        if not self.numero_serie:
            raise ValidationException("Numéro de série is required", field='numero_serie')
        
        if self.hardware_type not in [t[0] for t in self.HardwareType.CHOICES]:
            raise ValidationException(f"Invalid hardware type: {self.hardware_type}", field='hardware_type')
        
        if self.date_achat and self.fin_garantie and self.date_achat > self.fin_garantie:
            raise ValidationException("Warranty end date must be after purchase date", field='fin_garantie')
    
    def is_warranty_valid(self) -> bool:
        """Check if warranty is still valid."""
        if not self.fin_garantie:
            return False
        return self.fin_garantie > datetime.utcnow()
    
    def get_warranty_status(self) -> str:
        """Get warranty status."""
        if not self.fin_garantie:
            return "No warranty"
        if self.is_warranty_valid():
            return "Valid"
        return "Expired"
    
    def to_dict(self) -> dict:
        """Convert hardware asset to dictionary representation."""
        data = super().to_dict()
        data.update({
            'hardware_type': self.hardware_type,
            'marque': self.marque,
            'modele': self.modele,
            'numero_serie': self.numero_serie,
            'numero_inventaire': self.numero_inventaire,
            'fin_garantie': self.fin_garantie.isoformat() if self.fin_garantie else None,
            'specifications': self.specifications,
            'warranty_status': self.get_warranty_status(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the hardware asset."""
        return f"HardwareAsset(id={self._id}, type={self.hardware_type}, marque={self.marque}, modele={self.modele})"
