"""
Update Asset Command
Command for updating an existing asset.
"""

from typing import Optional, Dict, Any
import uuid
from datetime import datetime
from core.application.commands.base_command import BaseCommand
from core.domain.exceptions import ValidationException


class UpdateAssetCommand(BaseCommand):
    """
    Command for updating an existing asset.
    """
    
    def __init__(
        self,
        asset_id: uuid.UUID,
        asset_tag: Optional[str] = None,
        designation: Optional[str] = None,
        marque: Optional[str] = None,
        modele: Optional[str] = None,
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
        updated_by_id: Optional[uuid.UUID] = None
    ):
        super().__init__()
        
        self.asset_id = asset_id
        self.asset_tag = asset_tag
        self.designation = designation
        self.marque = marque
        self.modele = modele
        self.category_id = category_id
        self.date_achat = date_achat
        self.fin_garantie = fin_garantie
        self.specifications = specifications
        self.fournisseur_id = fournisseur_id
        self.marche_bc = marche_bc
        self.ministry_id = ministry_id
        self.direction_id = direction_id
        self.service_id = service_id
        self.office_id = office_id
        self.location_id = location_id
        self.updated_by_id = updated_by_id
    
    def validate(self) -> None:
        """Validate the command."""
        if not self.asset_id:
            raise ValidationException("Asset ID is required", field='asset_id')
        
        if self.date_achat and self.fin_garantie and self.date_achat > self.fin_garantie:
            raise ValidationException("Warranty end date must be after purchase date", field='fin_garantie')
