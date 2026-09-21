from django.db import models
import json

class ComplianceFramework(models.Model):
    """
    Exemple: OWASP Top 10, ISO27001, etc.
    """
    name = models.CharField(max_length=255, unique=True)
    version = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.name} v{self.version}"

class ComplianceControl(models.Model):
    """
    Exemple: A01:2021-Broken Access Control
    """
    STATUS_CHOICES = [
        ('IMPLEMENTED', 'Implemented'),
        ('PARTIAL', 'Partial'),
        ('NOT_IMPLEMENTED', 'Not Implemented'),
        ('NOT_APPLICABLE', 'Not Applicable'),
    ]

    framework = models.ForeignKey(ComplianceFramework, on_delete=models.CASCADE, related_name='controls')
    control_id = models.CharField(max_length=100) # e.g., A01, A.5.1
    name = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='NOT_IMPLEMENTED')
    notes = models.TextField(blank=True, help_text="Justification or implementation details.")

    class Meta:
        unique_together = ('framework', 'control_id')

    def __str__(self):
        return f"[{self.framework.name}] {self.control_id} - {self.name}"
