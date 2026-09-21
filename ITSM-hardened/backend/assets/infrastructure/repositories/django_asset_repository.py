"""
Django Asset Repository Implementation
Django ORM implementation of AssetRepository interface.
"""

import uuid
from typing import List, Optional
from datetime import datetime, timedelta
from django.db.models import Q
from core.infrastructure.persistence.base_repository import Repository
from assets.domain.repositories.asset_repository import AssetRepository
from assets.domain.entities.asset import Asset
from assets.infrastructure.models import DjangoAsset


class DjangoAssetRepository(AssetRepository):
    """
    Django ORM implementation of AssetRepository.
    Provides data access operations for Asset entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoAsset
    
    def save(self, entity: Asset) -> Asset:
        """Save an asset entity to the database."""
        django_asset = self._to_django_model(entity)
        django_asset.save()
        return self._to_domain_entity(django_asset)
    
    def delete(self, entity: Asset) -> None:
        """Delete an asset entity from the database."""
        django_asset = self._model.objects.get(id=entity.id)
        django_asset.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[Asset]:
        """Find an asset by ID."""
        try:
            django_asset = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_asset)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[Asset]:
        """Find all assets."""
        django_assets = self._model.objects.all()
        return [self._to_domain_entity(a) for a in django_assets]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if an asset with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[Asset]:
        """Find assets matching the given criteria."""
        django_assets = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def count(self) -> int:
        """Count all assets."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count assets matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_asset_tag(self, asset_tag: str) -> Optional[Asset]:
        """Find an asset by asset tag."""
        try:
            django_asset = self._model.objects.get(asset_tag=asset_tag)
            return self._to_domain_entity(django_asset)
        except self._model.DoesNotExist:
            return None
    
    def find_by_type(self, asset_type: str) -> List[Asset]:
        """Find all assets of a specific type."""
        django_assets = self._model.objects.filter(asset_type=asset_type)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_by_status(self, status: str) -> List[Asset]:
        """Find all assets with a specific status."""
        django_assets = self._model.objects.filter(status=status)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_by_organization(
        self,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None,
        location_id: Optional[uuid.UUID] = None
    ) -> List[Asset]:
        """Find assets by organization hierarchy."""
        query = Q()
        if ministry_id:
            query &= Q(ministry_id=ministry_id)
        if direction_id:
            query &= Q(direction_id=direction_id)
        if service_id:
            query &= Q(service_id=service_id)
        if office_id:
            query &= Q(office_id=office_id)
        if location_id:
            query &= Q(location_id=location_id)
        
        django_assets = self._model.objects.filter(query)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_by_category(self, category_id: uuid.UUID) -> List[Asset]:
        """Find all assets in a category."""
        django_assets = self._model.objects.filter(category_id=category_id)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_by_supplier(self, fournisseur_id: uuid.UUID) -> List[Asset]:
        """Find all assets from a specific supplier."""
        django_assets = self._model.objects.filter(fournisseur_id=fournisseur_id)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_expiring_warranties(self, days: int = 30) -> List[Asset]:
        """Find assets with warranties expiring within the specified days."""
        from assets.infrastructure.models import DjangoHardwareAsset
        expiry_date = datetime.utcnow() + timedelta(days=days)
        django_assets = DjangoHardwareAsset.objects.filter(
            fin_garantie__lte=expiry_date,
            fin_garantie__gte=datetime.utcnow()
        )
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_expiring_licenses(self, days: int = 30) -> List[Asset]:
        """Find software assets with licenses expiring within the specified days."""
        from assets.infrastructure.models import DjangoSoftwareAsset
        expiry_date = datetime.utcnow() + timedelta(days=days)
        django_assets = DjangoSoftwareAsset.objects.filter(
            date_expiration__lte=expiry_date,
            date_expiration__gte=datetime.utcnow()
        )
        return [self._to_domain_entity(a) for a in django_assets]
    
    def search(self, query: str) -> List[Asset]:
        """Search assets by designation, asset tag, or serial number."""
        django_assets = self._model.objects.filter(
            Q(designation__icontains=query) |
            Q(asset_tag__icontains=query)
        )
        return [self._to_domain_entity(a) for a in django_assets]
    
    def _to_django_model(self, entity: Asset) -> DjangoAsset:
        """Convert domain entity to Django model."""
        return DjangoAsset(
            id=entity.id,
            asset_tag=entity.asset_tag,
            designation=entity.designation,
            asset_type=entity.asset_type,
            status=entity.status,
            category_id=entity.category_id,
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
    
    def _to_domain_entity(self, django_model: DjangoAsset) -> Asset:
        """Convert Django model to domain entity."""
        return Asset(
            id=django_model.id,
            asset_tag=django_model.asset_tag,
            designation=django_model.designation,
            asset_type=django_model.asset_type,
            status=django_model.status,
            category_id=django_model.category_id,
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
