from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Policy(models.Model):
    """Base model for all security policies."""
    name = models.CharField(max_length=255, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class PasswordPolicy(Policy):
    """
    Règles de complexité des mots de passe.
    Configurable depuis l'interface d'administration.
    """
    min_length = models.IntegerField(default=12, validators=[MinValueValidator(8)])
    require_uppercase = models.BooleanField(default=True)
    require_lowercase = models.BooleanField(default=True)
    require_numbers = models.BooleanField(default=True)
    require_special_chars = models.BooleanField(default=True)
    prevent_password_reuse = models.IntegerField(default=5, help_text="Nombre d'anciens mots de passe à retenir.")
    max_age_days = models.IntegerField(default=90, help_text="Durée de vie maximale en jours.")
    lockout_threshold = models.IntegerField(default=5, help_text="Nombre de tentatives avant blocage.")
    lockout_duration_minutes = models.IntegerField(default=15)

    class Meta:
        verbose_name_plural = "Password Policies"

class MfaPolicy(Policy):
    """
    Règles d'application de l'authentification multifacteur.
    """
    enforce_for_all = models.BooleanField(default=True)
    grace_period_days = models.IntegerField(default=0, help_text="Délai pour configurer le MFA après la création du compte.")

    class Meta:
        verbose_name_plural = "MFA Policies"

class SessionPolicy(Policy):
    """
    Règles de gestion des sessions.
    """
    absolute_timeout_hours = models.IntegerField(default=12)
    idle_timeout_minutes = models.IntegerField(default=30)
    concurrent_sessions_per_user = models.IntegerField(default=3)
    detect_impossible_travel = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Session Policies"
