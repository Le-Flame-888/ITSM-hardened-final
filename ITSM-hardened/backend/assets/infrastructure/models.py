"""
Assets Infrastructure Models
Django ORM models for asset domain entities.
"""

import uuid
from django.db import models
from django.utils import timezone


class DjangoAsset(models.Model):
    """
    Django ORM model for Asset entity (abstract base).
    Represents the base asset model with common attributes.
    """
    
    class AssetType(models.TextChoices):
        HARDWARE = 'hardware', 'Hardware Asset'
        SOFTWARE = 'software', 'Software Asset'
        VIRTUAL_MACHINE = 'virtual_machine', 'Virtual Machine'
        SSL_CERTIFICATE = 'ssl_certificate', 'SSL Certificate'
        CLOUD_RESOURCE = 'cloud_resource', 'Cloud Resource'
        SUBSCRIPTION = 'subscription', 'Subscription'
        
        CHOICES = [
            (HARDWARE, 'Hardware Asset'),
            (SOFTWARE, 'Software Asset'),
            (VIRTUAL_MACHINE, 'Virtual Machine'),
            (SSL_CERTIFICATE, 'SSL Certificate'),
            (CLOUD_RESOURCE, 'Cloud Resource'),
            (SUBSCRIPTION, 'Subscription'),
        ]
    
    class AssetStatus(models.TextChoices):
        EN_STOCK = 'en_stock', 'En stock'
        ATTRIBUE = 'attribue', 'Attribué'
        EN_PANNE = 'en_panne', 'En panne'
        EN_REPARATION = 'en_reparation', 'En réparation'
        HORS_SERVICE = 'hors_service', 'Hors service'
        REFORME = 'reforme', 'Réformé'
        PERDU = 'perdu', 'Perdu'
        VOLE = 'vole', 'Volé'
        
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
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    asset_tag = models.CharField(max_length=50, unique=True, null=True, blank=True, db_comment="Unique asset tag")
    designation = models.CharField(max_length=255, db_comment="Asset designation/name")
    asset_type = models.CharField(max_length=50, choices=AssetType.CHOICES, db_comment="Type of asset")
    status = models.CharField(max_length=50, choices=AssetStatus.CHOICES, default=AssetStatus.EN_STOCK, db_comment="Asset status")
    category_id = models.UUIDField(null=True, blank=True, db_comment="ID of the asset category")
    date_achat = models.DateTimeField(null=True, blank=True, db_comment="Purchase date")
    fournisseur_id = models.UUIDField(null=True, blank=True, db_comment="ID of the supplier")
    marche_bc = models.CharField(max_length=100, blank=True, null=True, db_comment="Market/BC reference")
    
    # Organization hierarchy
    ministry_id = models.UUIDField(null=True, blank=True, db_comment="ID of the ministry")
    direction_id = models.UUIDField(null=True, blank=True, db_comment="ID of the direction")
    service_id = models.UUIDField(null=True, blank=True, db_comment="ID of the service")
    office_id = models.UUIDField(null=True, blank=True, db_comment="ID of the office")
    location_id = models.UUIDField(null=True, blank=True, db_comment="ID of the location")
    
    # Audit
    created_by_id = models.UUIDField(null=True, blank=True, db_comment="ID of the user who created the asset")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_comment="When the asset was created")
    updated_at = models.DateTimeField(auto_now=True, db_comment="When the asset was last updated")
    
    class Meta:
        verbose_name = "Asset"
        verbose_name_plural = "Assets"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['asset_tag']),
            models.Index(fields=['asset_type']),
            models.Index(fields=['status']),
            models.Index(fields=['ministry_id']),
            models.Index(fields=['direction_id']),
            models.Index(fields=['service_id']),
            models.Index(fields=['office_id']),
            models.Index(fields=['location_id']),
            models.Index(fields=['category_id']),
            models.Index(fields=['fournisseur_id']),
        ]
    
    def __str__(self):
        return f"{self.designation} ({self.asset_tag or self.id})"


class DjangoHardwareAsset(DjangoAsset):
    """
    Django ORM model for HardwareAsset entity.
    Represents physical hardware assets.
    """
    
    class HardwareType(models.TextChoices):
        PC = 'pc', 'Ordinateur'
        SERVEUR = 'serveur', 'Serveur'
        IMPRIMANTE = 'imprimante', 'Imprimante'
        SCANNER = 'scanner', 'Scanner'
        ROUTEUR = 'routeur', 'Routeur'
        SWITCH = 'switch', 'Switch'
        AUTRE = 'autre', 'Autre'
        
        CHOICES = [
            (PC, 'Ordinateur'),
            (SERVEUR, 'Serveur'),
            (IMPRIMANTE, 'Imprimante'),
            (SCANNER, 'Scanner'),
            (ROUTEUR, 'Routeur'),
            (SWITCH, 'Switch'),
            (AUTRE, 'Autre'),
        ]
    
    hardware_type = models.CharField(max_length=50, choices=HardwareType.CHOICES, db_comment="Type of hardware")
    marque = models.CharField(max_length=100, db_comment="Brand/Manufacturer")
    modele = models.CharField(max_length=100, db_comment="Model")
    numero_serie = models.CharField(max_length=100, db_comment="Serial number")
    numero_inventaire = models.CharField(max_length=100, unique=True, null=True, blank=True, db_comment="Inventory number")
    fin_garantie = models.DateTimeField(null=True, blank=True, db_comment="Warranty end date")
    specifications = models.JSONField(default=dict, null=True, blank=True, db_comment="Hardware specifications")
    
    class Meta:
        verbose_name = "Hardware Asset"
        verbose_name_plural = "Hardware Assets"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['hardware_type']),
            models.Index(fields=['marque']),
            models.Index(fields=['numero_serie']),
            models.Index(fields=['numero_inventaire']),
            models.Index(fields=['fin_garantie']),
        ]
    
    def __str__(self):
        return f"{self.marque} {self.modele} ({self.numero_serie})"


class DjangoSoftwareAsset(DjangoAsset):
    """
    Django ORM model for SoftwareAsset entity.
    Represents software assets and licenses.
    """
    
    nom_logiciel = models.CharField(max_length=200, db_comment="Software name")
    editeur = models.CharField(max_length=200, db_comment="Software publisher/editor")
    version = models.CharField(max_length=50, blank=True, null=True, db_comment="Software version")
    nombre_licences = models.PositiveIntegerField(default=1, db_comment="Number of licenses")
    date_expiration = models.DateTimeField(null=True, blank=True, db_comment="License expiration date")
    plateforme = models.CharField(max_length=100, blank=True, null=True, db_comment="Platform (e.g., Windows, Linux)")
    architecture = models.CharField(max_length=50, blank=True, null=True, db_comment="Architecture (e.g., x64, x86)")
    
    class Meta:
        verbose_name = "Software Asset"
        verbose_name_plural = "Software Assets"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['nom_logiciel']),
            models.Index(fields=['editeur']),
            models.Index(fields=['version']),
            models.Index(fields=['date_expiration']),
            models.Index(fields=['plateforme']),
        ]
    
    def __str__(self):
        return f"{self.nom_logiciel} {self.version or ''} ({self.editeur})"
