"""
Django Hardware Asset Repository Implementation
Django ORM implementation of HardwareAssetRepository interface.
"""

import uuid
from typing import List, Optional
from datetime import datetime
from core.infrastructure.persistence.base_repository import Repository
from assets.domain.repositories.hardware_asset_repository import HardwareAssetRepository
from assets.domain.entities.hardware_asset import HardwareAsset
from assets.infrastructure.models import DjangoHardwareAsset


class DjangoHardwareAssetRepository(HardwareAssetRepository):
    """
    Django ORM implementation of HardwareAssetRepository.
    Provides data access operations for HardwareAsset entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoHardwareAsset
    
    def save(self, entity: HardwareAsset) -> HardwareAsset:
        """Save a hardware asset entity to the database."""
        django_asset = self._to_django_model(entity)
        django_asset.save()
        return self._to_domain_entity(django_asset)
    
    def delete(self, entity: HardwareAsset) -> None:
        """Delete a hardware asset entity from the database."""
        django_asset = self._model.objects.get(id=entity.id)
        django_asset.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[HardwareAsset]:
        """Find a hardware asset by ID."""
        try:
            django_asset = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_asset)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[HardwareAsset]:
        """Find all hardware assets."""
        django_assets = self._model.objects.all()
        return [self._to_domain_entity(a) for a in django_assets]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if a hardware asset with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[HardwareAsset]:
        """Find hardware assets matching the given criteria."""
        django_assets = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def count(self) -> int:
        """Count all hardware assets."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count hardware assets matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_serial_number(self, numero_serie: str) -> Optional[HardwareAsset]:
        """Find a hardware asset by serial number."""
        try:
            django_asset = self._model.objects.get(numero_serie=numero_serie)
            return self._to_domain_entity(django_asset)
        except self._model.DoesNotExist:
            return None
    
    def find_by_inventory_number(self, numero_inventaire: str) -> Optional[HardwareAsset]:
        """Find a hardware asset by inventory number."""
        try:
            django_asset = self._model.objects.get(numero_inventaire=numero_inventaire)
            return self._to_domain_entity(django_asset)
        except self._model.DoesNotExist:
            return None
    
    def find_by_hardware_type(self, hardware_type: str) -> List[HardwareAsset]:
        """Find all hardware assets of a specific type."""
        django_assets = self._model.objects.filter(hardware_type=hardware_type)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_by_marque(self, marque: str) -> List[HardwareAsset]:
        """Find all hardware assets by brand."""
        django_assets = self._model.objects.filter(marque__icontains=marque)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_by_modele(self, modele: str) -> List[HardwareAsset]:
        """Find all hardware assets by model."""
        django_assets = self._model.objects.filter(modele__icontains=modele)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_with_valid_warranty(self) -> List[HardwareAsset]:
        """Find all hardware assets with valid warranties."""
        django_assets = self._model.objects.filter(
            fin_garantie__gt=datetime.utcnow()
        )
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_with_expired_warranty(self) -> List[HardwareAsset]:
        """Find all hardware assets with expired warranties."""
        django_assets = self._model.objects.filter(
            fin_garantie__lt=datetime.utcnow()
        )
        return [self._to_domain_entity(a) for a in django_assets]
    
    def _to_django_model(self, entity: HardwareAsset) -> DjangoHardwareAsset:
        """Convert domain entity to Django model."""
        return DjangoHardwareAsset(
            id=entity.id,
            asset_tag=entity.asset_tag,
            designation=entity.designation,
            hardware_type=entity.hardware_type,
            marque=entity.marque,
            modele=entity.modele,
            numero_serie=entity.numero_serie,
            numero_inventaire=entity.numero_inventaire,
            status=entity.status,
            category_id=entity.category_id,
            fin_garantie=entity.fin_garantie,
            specifications=entity.specifications,
            date_achat=entity.date_achat,
            fournisseur_id=entity.fournisseur_id,
            marche_bc=entity.marche_bc,
            ministry_id=entity.ministry_id,
            direction_id=entity.direction_id,
            service_id=entity.service_id,
            office_id=entity.office_id,
            location_id=entity.location_id,
            created_by_id=entity.created_by_id,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
    
    def _to_domain_entity(self, django_model: DjangoHardwareAsset) -> HardwareAsset:
        """Convert Django model to domain entity."""
        return HardwareAsset(
            id=django_model.id,
            asset_tag=django_model.asset_tag,
            designation=django_model.designation,
            hardware_type=django_model.hardware_type,
            marque=django_model.marque,
            modele=django_model.modele,
            numero_serie=django_model.numero_serie,
            numero_inventaire=django_model.numero_inventaire,
            status=django_model.status,
            category_id=django_model.category_id,
            fin_garantie=django_model.fin_garantie,
            specifications=django_model.specifications,
            date_achat=django_model.date_achat,
            fournisseur_id=django_model.fournisseur_id,
            marche_bc=django_model.marche_bc,
            ministry_id=django_model.ministry_id,
            direction_id=django_model.direction_id,
            service_id=django_model.service_id,
            office_id=django_model.office_id,
            location_id=django_model.location_id,
            created_by_id=django_model.created_by_id,
            created_at=django_model.created_at,
            updated_at=django_model.updated_at,
        )
