from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from assets.models import Actif
from organizations.models import Direction


User = get_user_model()


class SecurityRegressionTests(APITestCase):
    def setUp(self):
        self.direction_a = Direction.objects.create(nom="Direction A")
        self.direction_b = Direction.objects.create(nom="Direction B")
        self.manager = User.objects.create_user(
            email="manager@example.test",
            password="SecurePass123!@#",
            nom="Manager",
            prenom="A",
            role=User.Role.SERVICE_MANAGER,
            direction=self.direction_a,
        )
        self.employee_b = User.objects.create_user(
            email="employee-b@example.test",
            password="SecurePass123!@#",
            nom="Employee",
            prenom="B",
            role=User.Role.EMPLOYEE,
            direction=self.direction_b,
        )
        today = timezone.now().date()
        self.asset_a = Actif.objects.create(
            marque="Dell",
            modele="A",
            numero_serie="SEC-A",
            date_achat=today,
            fin_garantie=today + timedelta(days=365),
            direction=self.direction_a,
            created_by=self.manager,
        )
        self.asset_b = Actif.objects.create(
            marque="Lenovo",
            modele="B",
            numero_serie="SEC-B",
            date_achat=today,
            fin_garantie=today + timedelta(days=365),
            direction=self.direction_b,
            created_by=self.employee_b,
        )
        self.client.force_authenticate(self.manager)

    def test_asset_list_is_scoped_to_authenticated_users_direction(self):
        response = self.client.get(reverse("v1:actif-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        serials = {item["numero_serie"] for item in response.data["results"]}
        self.assertEqual(serials, {"SEC-A"})

    def test_cross_direction_asset_retrieve_is_hidden(self):
        response = self.client.get(
            reverse("v1:actif-detail", args=[self.asset_b.id])
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_cross_direction_asset_creation_is_rejected(self):
        today = timezone.now().date()
        response = self.client.post(
            reverse("v1:actif-list"),
            {
                "type": Actif.Type.PC,
                "marque": "HP",
                "modele": "EliteBook",
                "numero_serie": "SEC-CROSS-DIRECTION",
                "statut": Actif.Statut.EN_STOCK,
                "date_achat": today,
                "fin_garantie": today + timedelta(days=365),
                "direction": str(self.direction_b.id),
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(
            Actif.objects.filter(numero_serie="SEC-CROSS-DIRECTION").exists()
        )

    def test_executable_attachment_is_rejected(self):
        upload = SimpleUploadedFile(
            "malware.html",
            b"<script>alert(1)</script>",
            content_type="text/html",
        )
        response = self.client.post(
            reverse("v1:piece-jointe-list"),
            {"fichier": upload, "actif": str(self.asset_a.id)},
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_attachment_download_is_scoped_to_authenticated_users_direction(self):
        from assets.models import PieceJointe

        upload = SimpleUploadedFile(
            "note.txt", b"internal note", content_type="text/plain"
        )
        create_response = self.client.post(
            reverse("v1:piece-jointe-list"),
            {"fichier": upload, "actif": str(self.asset_a.id)},
            format="multipart",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        piece = PieceJointe.objects.get(actif=self.asset_a)

        download_url = reverse("v1:piece-jointe-download", kwargs={"pk": piece.pk})

        # Owning direction can download.
        same_direction_response = self.client.get(download_url)
        self.assertEqual(same_direction_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            same_direction_response["Content-Disposition"],
            'attachment; filename="note.txt"',
        )

        # A user in a different direction gets no access to the file,
        # matching the scoping already enforced on every other endpoint —
        # this is what previously would have been bypassable by exposing
        # MEDIA_ROOT directly (e.g. via nginx) instead of routing through
        # this authenticated, authorized action.
        self.client.force_authenticate(self.employee_b)
        cross_direction_response = self.client.get(download_url)
        self.assertIn(
            cross_direction_response.status_code,
            (status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND),
        )

        # Anonymous requests are rejected outright.
        self.client.force_authenticate(None)
        anon_response = self.client.get(download_url)
        self.assertEqual(anon_response.status_code, status.HTTP_401_UNAUTHORIZED)

