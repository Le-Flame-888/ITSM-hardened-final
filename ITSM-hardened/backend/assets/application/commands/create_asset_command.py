"""
Create Asset Command
Command for creating a new asset.
"""

from typing import Optional, Dict, Any
import uuid
from datetime import datetime
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class CreateAssetCommand(BaseCommand):
    """
    Command for creating a new asset.
    """
    
    def __init__(
        self,
        asset_type: str,
        marque: str,
        modele: str,
        numero_serie: str,
        asset_tag: Optional[str] = None,
        designation: Optional[str] = None,
        hardware_type: Optional[str] = None,
        category_id: Optional[uuid.UUID] = None,
        date_achat: Optional[datetime] = None,
        fin_garantie: Optional[datetime] = None,
        specifications: Optional[Dict[str, Any]] = None,
        fournisseur_id: Optional[uuid.UUID] = None,
        marche_bc: Optional[str] = None,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None,
        location_id: Optional[uuid.UUID] = None,
        created_by_id: Optional[uuid.UUID] = None
    ):
        super().__init__()
        
        self.asset_type = asset_type
        self.marque = marque
        self.modele = modele
        self.numero_serie = numero_serie
        self.asset_tag = asset_tag
        self.designation = designation
        self.hardware_type = hardware_type
        self.category_id = category_id
        self.date_achat = date_achat
        self.fin_garantie = fin_garantie
        self.specifications = specifications or {}
        self.fournisseur_id = fournisseur_id
        self.marche_bc = marche_bc
        self.ministry_id = ministry_id
        self.direction_id = direction_id
        self.service_id = service_id
        self.office_id = office_id
        self.location_id = location_id
        self.created_by_id = created_by_id
    
    def validate(self) -> None:
        """Validate the command."""
        if not self.marque:
            raise ValidationException("Marque is required", field='marque')
        
        if not self.modele:
            raise ValidationException("Modèle is required", field='modele')
        
        if not self.numero_serie:
            raise ValidationException("Numéro de série is required", field='numero_serie')
        
        if self.date_achat and self.fin_garantie and self.date_achat > self.fin_garantie:
            raise ValidationException("Warranty end date must be after purchase date", field='fin_garantie')
