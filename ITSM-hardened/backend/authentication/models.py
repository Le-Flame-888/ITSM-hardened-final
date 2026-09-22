import uuid
import pyotp
from django.conf import settings
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

# Reuse the Fernet-backed encrypted field already used for license keys, so
# TOTP secrets and MFA backup codes are also encrypted at rest instead of
# stored in plaintext (previously: plain CharField/JSONField — a database
# leak or read-only SQLi would have fully defeated MFA).
from assets.models import EncryptedCharField


class PasswordResetRequest(models.Model):
    """Durable, encrypted queue; web responses never look up accounts or send mail."""
    email = EncryptedCharField()
    status = models.CharField(max_length=16, default='pending', db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)


class PasswordResetToken(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    digest = models.CharField(max_length=64, unique=True)
    password_fingerprint = models.CharField(max_length=64)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("L'adresse email est obligatoire")
        email = self.normalize_email(email)
        extra_fields.setdefault('is_active', True)
        user = self.model(email=email, username=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'super_admin')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    class Role(models.TextChoices):
        SUPER_ADMIN = 'super_admin', 'Super Administrateur'
        IT_ADMIN = 'it_admin', 'Administrateur IT'
        IT_OPERATOR = 'it_operator', 'Opérateur IT'
        SERVICE_MANAGER = 'service_manager', 'Chef de service'
        AUDITOR = 'auditor', 'Auditeur'
        EMPLOYEE = 'employee', 'Employé'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=150, unique=True, blank=True, null=True)
    email = models.EmailField(unique=True, verbose_name="Adresse email")

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom']
    nom = models.CharField(max_length=100, verbose_name="Nom")
    prenom = models.CharField(max_length=100, verbose_name="Prénom")
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.EMPLOYEE,
        verbose_name="Rôle"
    )
    direction = models.ForeignKey(
        'organizations.Direction',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name="Direction"
    )
    # MFA fields for administrators
    mfa_enabled = models.BooleanField(default=False, verbose_name="MFA activé")
    mfa_secret = EncryptedCharField(blank=True, null=True, verbose_name="Secret MFA")
    mfa_backup_codes = models.JSONField(blank=True, null=True, verbose_name="Codes de secours MFA")

    # Notification settings
    email_notifications = models.BooleanField(default=True, verbose_name="Notifications par email")
    warranty_alerts = models.BooleanField(default=True, verbose_name="Alertes de garantie")
    licence_alerts = models.BooleanField(default=True, verbose_name="Alertes de licences")
    audit_alerts = models.BooleanField(default=False, verbose_name="Alertes d'audit")

    created_at = models.DateTimeField(auto_now_add=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom']

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.get_role_display()})"

    def generate_mfa_secret(self):
        """Generate a new MFA secret for the user."""
        self.mfa_secret = pyotp.random_base32()
        self.save()
        return self.mfa_secret

    def get_mfa_totp(self):
        """Get the TOTP object for the user."""
        if not self.mfa_secret:
            return None
        return pyotp.TOTP(self.mfa_secret)

    def verify_mfa_token(self, token, check_enabled=True):
        """Verify a MFA token."""
        if (check_enabled and not self.mfa_enabled) or not self.mfa_secret:
            return False
        totp = self.get_mfa_totp()
        return totp.verify(token, valid_window=1)

    def generate_backup_codes(self):
        """Generate backup codes for MFA."""
        import secrets
        backup_codes = []
        for _ in range(10):
            code = secrets.token_hex(4).upper()
            backup_codes.append(code)
        self.mfa_backup_codes = backup_codes
        self.save()
        return backup_codes

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        ordering = ['nom', 'prenom']


class Permission(models.Model):
    class PermissionType(models.TextChoices):
        ASSET_READ = 'asset_read', 'Lire les actifs'
        ASSET_CREATE = 'asset_create', 'Créer des actifs'
        ASSET_UPDATE = 'asset_update', 'Modifier les actifs'
        ASSET_DELETE = 'asset_delete', 'Supprimer les actifs'
        USER_READ = 'user_read', 'Lire les utilisateurs'
        USER_UPDATE = 'user_update', 'Modifier les utilisateurs'
        USER_DELETE = 'user_delete', 'Supprimer les utilisateurs'
        REPORT_VIEW = 'report_view', 'Voir les rapports'
        AUDIT_VIEW = 'audit_view', 'Voir les audits'
        ASSIGNMENT_MANAGE = 'assignment_manage', 'Gérer les attributions'
        MAINTENANCE_MANAGE = 'maintenance_manage', 'Gérer la maintenance'
        NEED_REQUEST_MANAGE = 'need_request_manage', 'Gérer les demandes de besoin'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=50, unique=True, choices=PermissionType.choices, verbose_name="Code de permission")
    description = models.CharField(max_length=200, verbose_name="Description")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.get_code_display()

    class Meta:
        verbose_name = "Permission"
        verbose_name_plural = "Permissions"
        ordering = ['code']


class RolePermission(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=20, choices=CustomUser.Role.choices, verbose_name="Rôle")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name='role_permissions', verbose_name="Permission")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_role_display()} - {self.permission}"

    class Meta:
        verbose_name = "Permission de rôle"
        verbose_name_plural = "Permissions de rôle"
        unique_together = ['role', 'permission']
        ordering = ['role', 'permission']
