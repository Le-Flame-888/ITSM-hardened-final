"""
Django Software Asset Repository Implementation
Django ORM implementation of SoftwareAssetRepository interface.
"""

import uuid
from typing import List, Optional
from datetime import datetime
from core.infrastructure.persistence.base_repository import Repository
from assets.domain.repositories.software_asset_repository import SoftwareAssetRepository
from assets.domain.entities.software_asset import SoftwareAsset
from assets.infrastructure.models import DjangoSoftwareAsset


class DjangoSoftwareAssetRepository(SoftwareAssetRepository):
    """
    Django ORM implementation of SoftwareAssetRepository.
    Provides data access operations for SoftwareAsset entity using Django ORM.
    """
    
    def __init__(self):
        self._model = DjangoSoftwareAsset
    
    def save(self, entity: SoftwareAsset) -> SoftwareAsset:
        """Save a software asset entity to the database."""
        django_asset = self._to_django_model(entity)
        django_asset.save()
        return self._to_domain_entity(django_asset)
    
    def delete(self, entity: SoftwareAsset) -> None:
        """Delete a software asset entity from the database."""
        django_asset = self._model.objects.get(id=entity.id)
        django_asset.delete()
    
    def find_by_id(self, entity_id: uuid.UUID) -> Optional[SoftwareAsset]:
        """Find a software asset by ID."""
        try:
            django_asset = self._model.objects.get(id=entity_id)
            return self._to_domain_entity(django_asset)
        except self._model.DoesNotExist:
            return None
    
    def find_all(self) -> List[SoftwareAsset]:
        """Find all software assets."""
        django_assets = self._model.objects.all()
        return [self._to_domain_entity(a) for a in django_assets]
    
    def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if a software asset with the given ID exists."""
        return self._model.objects.filter(id=entity_id).exists()
    
    def find_by_criteria(self, criteria: dict) -> List[SoftwareAsset]:
        """Find software assets matching the given criteria."""
        django_assets = self._model.objects.filter(**criteria)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def count(self) -> int:
        """Count all software assets."""
        return self._model.objects.count()
    
    def count_by_criteria(self, criteria: dict) -> int:
        """Count software assets matching the given criteria."""
        return self._model.objects.filter(**criteria).count()
    
    def find_by_software_name(self, nom_logiciel: str) -> List[SoftwareAsset]:
        """Find all software assets by software name."""
        django_assets = self._model.objects.filter(nom_logiciel__icontains=nom_logiciel)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_by_editor(self, editeur: str) -> List[SoftwareAsset]:
        """Find all software assets by editor/publisher."""
        django_assets = self._model.objects.filter(editeur__icontains=editeur)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_by_version(self, version: str) -> List[SoftwareAsset]:
        """Find all software assets by version."""
        django_assets = self._model.objects.filter(version__icontains=version)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_by_plateforme(self, plateforme: str) -> List[SoftwareAsset]:
        """Find all software assets by platform."""
        django_assets = self._model.objects.filter(plateforme__icontains=plateforme)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_with_valid_license(self) -> List[SoftwareAsset]:
        """Find all software assets with valid licenses."""
        django_assets = self._model.objects.filter(
            date_expiration__gt=datetime.utcnow()
        )
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_with_expired_license(self) -> List[SoftwareAsset]:
        """Find all software assets with expired licenses."""
        django_assets = self._model.objects.filter(
            date_expiration__lt=datetime.utcnow()
        )
        return [self._to_domain_entity(a) for a in django_assets]
    
    def find_perpetual_licenses(self) -> List[SoftwareAsset]:
        """Find all software assets with perpetual licenses."""
        django_assets = self._model.objects.filter(date_expiration__isnull=True)
        return [self._to_domain_entity(a) for a in django_assets]
    
    def _to_django_model(self, entity: SoftwareAsset) -> DjangoSoftwareAsset:
        """Convert domain entity to Django model."""
        return DjangoSoftwareAsset(
            id=entity.id,
            asset_tag=entity.asset_tag,
            designation=entity.designation,
            nom_logiciel=entity.nom_logiciel,
            editeur=entity.editeur,
            version=entity.version,
            nombre_licences=entity.nombre_licences,
            date_expiration=entity.date_expiration,
            plateforme=entity.plateforme,
            architecture=entity.architecture,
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
    
    def _to_domain_entity(self, django_model: DjangoSoftwareAsset) -> SoftwareAsset:
        """Convert Django model to domain entity."""
        return SoftwareAsset(
            id=django_model.id,
            asset_tag=django_model.asset_tag,
            designation=django_model.designation,
            nom_logiciel=django_model.nom_logiciel,
            editeur=django_model.editeur,
            version=django_model.version,
            nombre_licences=django_model.nombre_licences,
            date_expiration=django_model.date_expiration,
            plateforme=django_model.plateforme,
            architecture=django_model.architecture,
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
