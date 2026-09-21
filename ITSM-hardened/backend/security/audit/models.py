import hashlib
import json
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class ImmutableAuditLog(models.Model):
    """
    Niveau 1, 2, 3 Audit Log : 
    - Immuable (assuré par des triggers PostgreSQL empêchant UPDATE et DELETE)
    - Chaîné cryptographiquement (mini-blockchain) pour détecter toute falsification.
    """
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255)
    resource_type = models.CharField(max_length=255)
    resource_id = models.CharField(max_length=255, null=True, blank=True)
    changes = models.JSONField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    # Hash Chain Fields (Niveau 3)
    previous_hash = models.CharField(max_length=64, null=True, blank=True)
    hash = models.CharField(max_length=64, editable=False)
    signature = models.TextField(null=True, blank=True)  # Signed with a private key (optional for now)

    class Meta:
        db_table = 'security_audit_logs'
        ordering = ['-timestamp']

    def calculate_hash(self):
        """Calcule le SHA-256 de cet événement + le hash du précédent."""
        payload = {
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "user_id": self.user_id,
            "action": self.action,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "changes": self.changes,
            "ip_address": self.ip_address,
            "previous_hash": self.previous_hash
        }
        payload_str = json.dumps(payload, sort_keys=True)
        return hashlib.sha256(payload_str.encode('utf-8')).hexdigest()

    def save(self, *args, **kwargs):
        if not self.pk:
            # S'il s'agit d'une création, on chaîne avec le hash du dernier événement
            last_log = ImmutableAuditLog.objects.order_by('-id').first()
            if last_log:
                self.previous_hash = last_log.hash
            else:
                self.previous_hash = "GENESIS"
            
            self.hash = self.calculate_hash()
            
            # TODO: Implémenter la signature cryptographique (RSA/ECDSA) du hash
            # self.signature = sign(self.hash)
            
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.timestamp} - {self.action} by {self.user}"
