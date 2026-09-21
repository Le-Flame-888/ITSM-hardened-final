from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from audit.models import AuditLog


User = get_user_model()


class AuditAccessSecurityTests(APITestCase):
    def setUp(self):
        self.employee = User.objects.create_user(
            email="employee@example.test",
            password="SecurePass123!@#",
            nom="Employee",
            prenom="User",
            role=User.Role.EMPLOYEE,
        )
        self.auditor = User.objects.create_user(
            email="auditor@example.test",
            password="SecurePass123!@#",
            nom="Audit",
            prenom="User",
            role=User.Role.AUDITOR,
        )
        AuditLog.objects.create(
            user_email="sensitive@example.test",
            action="LOGIN",
            entity="Authentication",
            entity_id="sensitive-id",
            ip_address="192.0.2.10",
        )

    def test_employee_cannot_read_audit_logs(self):
        self.client.force_authenticate(self.employee)
        response = self.client.get(reverse("v1:audit-log-list"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_auditor_can_read_audit_logs(self):
        self.client.force_authenticate(self.auditor)
        response = self.client.get(reverse("v1:audit-log-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
