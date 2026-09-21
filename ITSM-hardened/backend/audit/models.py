import uuid
from django.db import models
from django.conf import settings

class AuditLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
        verbose_name="Utilisateur"
    )
    user_email = models.EmailField(blank=True, null=True, verbose_name="Email de l'utilisateur")
    action = models.CharField(max_length=50, verbose_name="Action")
    entity = models.CharField(max_length=100, verbose_name="Entité")
    entity_id = models.CharField(max_length=100, verbose_name="ID de l'entité")
    old_state = models.JSONField(blank=True, null=True, verbose_name="Ancien état")
    new_state = models.JSONField(blank=True, null=True, verbose_name="Nouvel état")
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name="Adresse IP")
    user_agent = models.TextField(blank=True, null=True, verbose_name="User Agent")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date/Heure")

    def __str__(self):
        user_str = self.user_email or "Système/Anonyme"
        return f"[{self.created_at}] {user_str} - {self.action} on {self.entity} ({self.entity_id})"

    class Meta:
        verbose_name = "Journal d'audit"
        verbose_name_plural = "Journaux d'audit"
        ordering = ['-created_at']
