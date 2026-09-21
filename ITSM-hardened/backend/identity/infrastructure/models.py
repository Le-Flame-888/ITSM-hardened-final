"""
Identity Infrastructure Models
Django ORM models for identity domain entities.
"""

import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone


class DjangoUser(models.Model):
    """
    Django ORM model for User entity.
    Represents a user in the system with authentication and authorization capabilities.
    """
    
    class Role(models.TextChoices):
        SUPER_ADMIN = 'super_admin', 'Super Admin'
        IT_ADMIN = 'it_admin', 'IT Admin'
        SERVICE_MANAGER = 'service_manager', 'Service Manager'
        IT_OPERATOR = 'it_operator', 'IT Operator'
        AUDITOR = 'auditor', 'Auditor'
        EMPLOYEE = 'employee', 'Employee'
        
        CHOICES = [
            (SUPER_ADMIN, 'Super Admin'),
            (IT_ADMIN, 'IT Admin'),
            (SERVICE_MANAGER, 'Service Manager'),
            (IT_OPERATOR, 'IT Operator'),
            (AUDITOR, 'Auditor'),
            (EMPLOYEE, 'Employee'),
        ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_comment="User's email address")
    nom = models.CharField(max_length=100, db_comment="User's last name")
    prenom = models.CharField(max_length=100, db_comment="User's first name")
    role = models.CharField(max_length=50, choices=Role.CHOICES, default=Role.EMPLOYEE, db_comment="User's role")
    username = models.CharField(max_length=100, unique=True, null=True, blank=True, db_comment="Username for login")
    password = models.CharField(max_length=255, db_comment="Hashed password")
    
    # Organization hierarchy
    ministry_id = models.UUIDField(null=True, blank=True, db_comment="ID of the ministry")
    direction_id = models.UUIDField(null=True, blank=True, db_comment="ID of the direction")
    service_id = models.UUIDField(null=True, blank=True, db_comment="ID of the service")
    office_id = models.UUIDField(null=True, blank=True, db_comment="ID of the office")
    location_id = models.UUIDField(null=True, blank=True, db_comment="ID of the location")
    
    # MFA
    mfa_enabled = models.BooleanField(default=False, db_comment="Whether MFA is enabled")
    mfa_secret = models.CharField(max_length=255, null=True, blank=True, db_comment="MFA secret key")
    mfa_backup_codes = models.JSONField(default=list, null=True, blank=True, db_comment="MFA backup codes")
    
    # Notification preferences
    email_notifications = models.BooleanField(default=True, db_comment="Email notifications enabled")
    warranty_alerts = models.BooleanField(default=False, db_comment="Warranty expiration alerts")
    licence_alerts = models.BooleanField(default=False, db_comment="License expiration alerts")
    audit_alerts = models.BooleanField(default=False, db_comment="Audit log alerts")
    
    # Account status
    is_active = models.BooleanField(default=True, db_comment="Whether the account is active")
    is_locked = models.BooleanField(default=False, db_comment="Whether the account is locked")
    failed_login_attempts = models.PositiveIntegerField(default=0, db_comment="Number of failed login attempts")
    last_login = models.DateTimeField(null=True, blank=True, db_comment="Last successful login timestamp")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_comment="When the user was created")
    updated_at = models.DateTimeField(auto_now=True, db_comment="When the user was last updated")
    
    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ['nom', 'prenom']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['username']),
            models.Index(fields=['role']),
            models.Index(fields=['ministry_id']),
            models.Index(fields=['direction_id']),
            models.Index(fields=['service_id']),
            models.Index(fields=['office_id']),
            models.Index(fields=['is_active']),
            models.Index(fields=['is_locked']),
        ]
    
    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.email})"


class DjangoRole(models.Model):
    """
    Django ORM model for Role entity.
    Represents a role in the RBAC system.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=50, unique=True, db_comment="Role code")
    name = models.CharField(max_length=100, db_comment="Role name")
    description = models.TextField(blank=True, null=True, db_comment="Role description")
    is_system_role = models.BooleanField(default=False, db_comment="Whether this is a system role (non-deletable)")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_comment="When the role was created")
    updated_at = models.DateTimeField(auto_now=True, db_comment="When the role was last updated")
    
    class Meta:
        verbose_name = "Role"
        verbose_name_plural = "Roles"
        ordering = ['code']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['is_system_role']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class DjangoPermission(models.Model):
    """
    Django ORM model for Permission entity.
    Represents a permission in the RBAC system.
    """
    
    class Resource(models.TextChoices):
        USER = 'user', 'User'
        ASSET = 'asset', 'Asset'
        AUDIT = 'audit', 'Audit Log'
        ORGANIZATION = 'organization', 'Organization'
        REPORT = 'report', 'Report'
        
        CHOICES = [
            (USER, 'User'),
            (ASSET, 'Asset'),
            (AUDIT, 'Audit Log'),
            (ORGANIZATION, 'Organization'),
            (REPORT, 'Report'),
        ]
    
    class Action(models.TextChoices):
        CREATE = 'create', 'Create'
        READ = 'read', 'Read'
        UPDATE = 'update', 'Update'
        DELETE = 'delete', 'Delete'
        MANAGE = 'manage', 'Manage'
        VIEW = 'view', 'View'
        
        CHOICES = [
            (CREATE, 'Create'),
            (READ, 'Read'),
            (UPDATE, 'Update'),
            (DELETE, 'Delete'),
            (MANAGE, 'Manage'),
            (VIEW, 'View'),
        ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=100, unique=True, db_comment="Permission code")
    resource = models.CharField(max_length=50, choices=Resource.CHOICES, db_comment="Resource this permission applies to")
    action = models.CharField(max_length=50, choices=Action.CHOICES, db_comment="Action this permission grants")
    description = models.TextField(blank=True, null=True, db_comment="Permission description")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_comment="When the permission was created")
    updated_at = models.DateTimeField(auto_now=True, db_comment="When the permission was last updated")
    
    class Meta:
        verbose_name = "Permission"
        verbose_name_plural = "Permissions"
        ordering = ['resource', 'action']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['resource']),
            models.Index(fields=['action']),
            models.Index(fields=['resource', 'action']),
        ]
    
    def __str__(self):
        return f"{self.get_resource_display()} - {self.get_action_display()} ({self.code})"


class RolePermission(models.Model):
    """
    Many-to-many relationship between Role and Permission.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.ForeignKey(DjangoRole, on_delete=models.CASCADE, related_name='permissions', db_comment="Role")
    permission = models.ForeignKey(DjangoPermission, on_delete=models.CASCADE, related_name='roles', db_comment="Permission")
    
    class Meta:
        verbose_name = "Role Permission"
        verbose_name_plural = "Role Permissions"
        unique_together = ['role', 'permission']
        indexes = [
            models.Index(fields=['role', 'permission']),
        ]
    
    def __str__(self):
        return f"{self.role.code} - {self.permission.code}"
