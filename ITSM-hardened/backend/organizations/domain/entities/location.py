"""
Location Entity
Represents physical location details (building, floor, room).
"""

import uuid
from typing import Optional
from datetime import datetime
from core.domain.entities import Entity
from core.domain.exceptions import ValidationException


class Location(Entity):
    """
    Location entity representing physical location details.
    Belongs to an office.
    """
    
    def __init__(
        self,
        id: Optional[uuid.UUID] = None,
        office_id: uuid.UUID = None,
        nom: str = '',
        batiment: Optional[str] = None,
        etage: Optional[str] = None,
        salle: Optional[str] = None,
        adresse: Optional[str] = None,
        code_postal: Optional[str] = None,
        ville: Optional[str] = None,
        coordonnees_gps: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id, created_at, updated_at)
        
        self.office_id = office_id
        self.nom = nom
        self.batiment = batiment
        self.etage = etage
        self.salle = salle
        self.adresse = adresse
        self.code_postal = code_postal
        self.ville = ville
        self.coordonnees_gps = coordonnees_gps
    
    def validate(self) -> None:
        """Validate location data."""
        if not self.office_id:
            raise ValidationException("Office ID is required", field='office_id')
        
        if not self.nom:
            raise ValidationException("Location name is required", field='nom')
    
    def get_full_address(self) -> str:
        """Get the full address string."""
        parts = []
        if self.adresse:
            parts.append(self.adresse)
        if self.code_postal:
            parts.append(self.code_postal)
        if self.ville:
            parts.append(self.ville)
        return ', '.join(parts)
    
    def get_location_description(self) -> str:
        """Get a human-readable location description."""
        parts = [self.nom]
        if self.batiment:
            parts.append(f"Bâtiment {self.batiment}")
        if self.etage:
            parts.append(f"Étage {self.etage}")
        if self.salle:
            parts.append(f"Salle {self.salle}")
        return ' - '.join(parts)
    
    def to_dict(self) -> dict:
        """Convert location to dictionary representation."""
        data = super().to_dict()
        data.update({
            'office_id': str(self.office_id) if self.office_id else None,
            'nom': self.nom,
            'batiment': self.batiment,
            'etage': self.etage,
            'salle': self.salle,
            'adresse': self.adresse,
            'code_postal': self.code_postal,
            'ville': self.ville,
            'coordonnees_gps': self.coordonnees_gps,
            'full_address': self.get_full_address(),
            'location_description': self.get_location_description(),
        })
        return data
    
    def __repr__(self) -> str:
        """String representation of the location."""
        return f"Location(id={self._id}, nom={self.nom}, description={self.get_location_description()})"
