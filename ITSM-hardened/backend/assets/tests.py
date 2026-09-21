from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from organizations.models import Direction
from assets.models import Actif, Attribution
from assets.services import assign_asset_to_user, close_attribution, reform_asset
from audit.models import AuditLog

User = get_user_model()

class AssetsLifecycleTestCase(TestCase):
    def setUp(self):
        self.direction = Direction.objects.create(nom="Direction Test", responsable="Responsable Test")
        self.admin = User.objects.create_user(
            email="admin@test.gov.ma",
            nom="Admin",
            prenom="Admin",
            role="admin_dsi"
        )
        self.admin.set_password("SecurePass123!@#")
        self.admin.save()
        
        self.agent = User.objects.create_user(
            email="agent@test.gov.ma",
            nom="Agent",
            prenom="Agent",
            role="agent"
        )
        self.agent.set_password("SecurePass123!@#")
        self.agent.save()

        self.actif = Actif.objects.create(
            type=Actif.Type.PC,
            marque="Dell",
            modele="Latitude 5440",
            numero_serie="NS-DELL-001",
            statut=Actif.Statut.EN_STOCK,
            date_achat=timezone.now().date() - timedelta(days=10),
            fin_garantie=timezone.now().date() + timedelta(days=365),
            direction=self.direction,
            created_by=self.admin
        )

    def test_assign_asset_to_user(self):
        # Initial status should be EN_STOCK
        self.assertEqual(self.actif.statut, Actif.Statut.EN_STOCK)
        
        # Assign asset to agent
        today = timezone.now().date()
        attr = assign_asset_to_user(
            actif=self.actif,
            user=self.agent,
            date_debut=today,
            created_by=self.admin
        )

        # Actif status should update to ATTRIBUE
        self.actif.refresh_from_db()
        self.assertEqual(self.actif.statut, Actif.Statut.ATTRIBUE)
        
        # Verify attribution
        self.assertEqual(attr.user, self.agent)
        self.assertIsNone(attr.date_fin)

        # Closing the attribution
        close_attribution(attr)
        self.actif.refresh_from_db()
        self.assertEqual(self.actif.statut, Actif.Statut.EN_STOCK)

    def test_reformed_asset_cannot_be_assigned(self):
        # Reform asset
        reform_asset(self.actif, notes="Reforme test", user=self.admin)
        self.assertEqual(self.actif.statut, Actif.Statut.REFORME)

        # Attempt assignment (should raise ValidationError)
        today = timezone.now().date()
        with self.assertRaises(ValidationError):
            assign_asset_to_user(
                actif=self.actif,
                user=self.agent,
                date_debut=today,
                created_by=self.admin
            )

    def test_audit_logs_signals(self):
        # Clear logs first
        AuditLog.objects.all().delete()
        
        # Make a change
        self.actif.localisation = "Nouveau bureau"
        self.actif.save()

        # An AuditLog entry should be automatically created via post_save signal
        logs = AuditLog.objects.filter(entity="Actif", entity_id=str(self.actif.id))
        self.assertTrue(logs.exists())
        log = logs.first()
        self.assertEqual(log.action, "UPDATE")
        self.assertEqual(log.new_state.get("localisation"), "Nouveau bureau")
