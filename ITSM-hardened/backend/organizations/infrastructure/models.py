"""
Organizations Infrastructure Models
Django ORM models for organization domain entities.
"""

import uuid
from django.db import models
from django.utils import timezone


class DjangoMinistry(models.Model):
    """
    Django ORM model for Ministry entity.
    Represents the top-level organizational unit.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=200, db_comment="Ministry name")
    code = models.CharField(max_length=50, unique=True, db_comment="Ministry code")
    adresse = models.TextField(blank=True, null=True, db_comment="Ministry address")
    telephone = models.CharField(max_length=50, blank=True, null=True, db_comment="Ministry phone number")
    email = models.EmailField(blank=True, null=True, db_comment="Ministry email")
    ministre = models.CharField(max_length=200, blank=True, null=True, db_comment="Minister name")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_comment="When the ministry was created")
    updated_at = models.DateTimeField(auto_now=True, db_comment="When the ministry was last updated")
    
    class Meta:
        verbose_name = "Ministry"
        verbose_name_plural = "Ministries"
        ordering = ['nom']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['nom']),
        ]
    
    def __str__(self):
        return f"{self.nom} ({self.code})"


class DjangoDirection(models.Model):
    """
    Django ORM model for Direction entity.
    Represents the directorate level with support for sub-directions.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ministry = models.ForeignKey(DjangoMinistry, on_delete=models.CASCADE, related_name='directions', db_comment="Parent ministry")
    nom = models.CharField(max_length=200, db_comment="Direction name")
    code = models.CharField(max_length=50, db_comment="Direction code")
    direction_parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='sub_directions', db_comment="Parent direction (for sub-directions)")
    responsable = models.CharField(max_length=200, blank=True, null=True, db_comment="Responsible person")
    directeur = models.CharField(max_length=200, blank=True, null=True, db_comment="Director name")
    budget = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, db_comment="Direction budget")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_comment="When the direction was created")
    updated_at = models.DateTimeField(auto_now=True, db_comment="When the direction was last updated")
    
    class Meta:
        verbose_name = "Direction"
        verbose_name_plural = "Directions"
        ordering = ['ministry', 'nom']
        indexes = [
            models.Index(fields=['ministry']),
            models.Index(fields=['code']),
            models.Index(fields=['direction_parent']),
            models.Index(fields=['ministry', 'direction_parent']),
        ]
    
    def __str__(self):
        return f"{self.nom} ({self.code})"


class DjangoService(models.Model):
    """
    Django ORM model for Service entity.
    Represents the service/department level.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    direction = models.ForeignKey(DjangoDirection, on_delete=models.CASCADE, related_name='services', db_comment="Parent direction")
    nom = models.CharField(max_length=200, db_comment="Service name")
    code = models.CharField(max_length=50, db_comment="Service code")
    chef = models.CharField(max_length=200, blank=True, null=True, db_comment="Service chef")
    description = models.TextField(blank=True, null=True, db_comment="Service description")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_comment="When the service was created")
    updated_at = models.DateTimeField(auto_now=True, db_comment="When the service was last updated")
    
    class Meta:
        verbose_name = "Service"
        verbose_name_plural = "Services"
        ordering = ['direction', 'nom']
        indexes = [
            models.Index(fields=['direction']),
            models.Index(fields=['code']),
        ]
    
    def __str__(self):
        return f"{self.nom} ({self.code})"


class DjangoOffice(models.Model):
    """
    Django ORM model for Office entity.
    Represents physical office space.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service = models.ForeignKey(DjangoService, on_delete=models.CASCADE, related_name='offices', db_comment="Parent service")
    nom = models.CharField(max_length=200, db_comment="Office name")
    code = models.CharField(max_length=50, db_comment="Office code")
    capacite = models.PositiveIntegerField(default=0, db_comment="Office capacity (number of people)")
    telephone = models.CharField(max_length=50, blank=True, null=True, db_comment="Office phone number")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_comment="When the office was created")
    updated_at = models.DateTimeField(auto_now=True, db_comment="When the office was last updated")
    
    class Meta:
        verbose_name = "Office"
        verbose_name_plural = "Offices"
        ordering = ['service', 'nom']
        indexes = [
            models.Index(fields=['service']),
            models.Index(fields=['code']),
        ]
    
    def __str__(self):
        return f"{self.nom} ({self.code})"


class DjangoLocation(models.Model):
    """
    Django ORM model for Location entity.
    Represents physical location details.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    office = models.ForeignKey(DjangoOffice, on_delete=models.CASCADE, related_name='locations', db_comment="Parent office")
    nom = models.CharField(max_length=200, db_comment="Location name")
    batiment = models.CharField(max_length=100, blank=True, null=True, db_comment="Building name")
    etage = models.CharField(max_length=50, blank=True, null=True, db_comment="Floor number")
    salle = models.CharField(max_length=100, blank=True, null=True, db_comment="Room number")
    adresse = models.TextField(blank=True, null=True, db_comment="Street address")
    code_postal = models.CharField(max_length=20, blank=True, null=True, db_comment="Postal code")
    ville = models.CharField(max_length=100, blank=True, null=True, db_comment="City")
    coordonnees_gps = models.CharField(max_length=100, blank=True, null=True, db_comment="GPS coordinates")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_comment="When the location was created")
    updated_at = models.DateTimeField(auto_now=True, db_comment="When the location was last updated")
    
    class Meta:
        verbose_name = "Location"
        verbose_name_plural = "Locations"
        ordering = ['office', 'nom']
        indexes = [
            models.Index(fields=['office']),
            models.Index(fields=['ville']),
            models.Index(fields=['batiment']),
        ]
    
    def __str__(self):
        return f"{self.nom} - {self.batiment} - {self.etage}" if self.batiment else self.nom
