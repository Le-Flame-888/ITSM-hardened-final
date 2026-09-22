"""Production database/API acceptance checks; run with PostgreSQLRunner."""
from datetime import timedelta
from unittest import skipUnless

import pyotp
from django.contrib.auth import get_user_model
from django.db import connection
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from assets.models import Actif, Attribution, Licence
from audit.models import AuditLog
from organizations.models import Direction

User = get_user_model()


@skipUnless(connection.vendor == 'postgresql', 'Requires a real PostgreSQL database')
class PostgreSQLAcceptanceTests(APITestCase):
    def setUp(self):
        self.password = 'PostgresTest123!@#'
        self.direction = Direction.objects.create(nom='PostgreSQL acceptance')
        self.admin = User.objects.create_superuser(
            email='pg-admin@example.test', password=self.password,
            nom='Admin', prenom='PG', role='super_admin', direction=self.direction,
        )
        self.employee = User.objects.create_user(
            email='pg-employee@example.test', password=self.password,
            nom='Employee', prenom='PG', role='employee', direction=self.direction,
        )
        self.today = timezone.localdate()
        response = self.client.post(reverse('v1:token_obtain_pair'), {
            'email': self.admin.email, 'password': self.password,
        }, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.tokens = response.data
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + response.data['access'])

    def create_asset(self):
        response = self.client.post(reverse('v1:actif-list'), {
            'marque': 'Dell', 'modele': 'PostgreSQL', 'numero_serie': 'PG-001',
            'date_achat': self.today.isoformat(),
            'fin_garantie': (self.today + timedelta(days=365)).isoformat(),
            'direction': str(self.direction.pk),
        }, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        return Actif.objects.get(pk=response.data['id'])

    def test_connection_uses_tls_and_unprivileged_role(self):
        with connection.cursor() as cursor:
            cursor.execute('SELECT ssl FROM pg_stat_ssl WHERE pid = pg_backend_pid()')
            self.assertTrue(cursor.fetchone()[0])
            cursor.execute('SELECT rolsuper, rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname = current_user')
            self.assertEqual(cursor.fetchone(), (False, False, False))
        self.assertEqual(connection.settings_dict['OPTIONS']['sslmode'], 'verify-full')

    def test_asset_crud_and_json_audit(self):
        asset = self.create_asset()
        detail = reverse('v1:actif-detail', args=[asset.pk])
        self.assertEqual(self.client.get(detail).status_code, 200)
        self.assertEqual(self.client.get(reverse('v1:actif-list')).status_code, 200)
        response = self.client.patch(detail, {'localisation': 'Bureau PostgreSQL'}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertTrue(AuditLog.objects.filter(
            entity='Actif', entity_id=str(asset.pk),
            new_state__localisation='Bureau PostgreSQL',
        ).exists())
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertFalse(Actif.objects.filter(pk=asset.pk).exists())

    def test_duplicate_serial_rejected_without_database_error(self):
        self.create_asset()
        response = self.client.post(reverse('v1:actif-list'), {
            'marque': 'Dell', 'modele': 'Duplicate', 'numero_serie': 'PG-001',
            'date_achat': self.today.isoformat(), 'fin_garantie': self.today.isoformat(),
            'direction': str(self.direction.pk),
        }, format='json')
        self.assertEqual(response.status_code, 400, response.data)

    def test_assignment_reassignment_and_return(self):
        asset = self.create_asset()
        payload = {'actif': str(asset.pk), 'user': str(self.employee.pk),
                   'date_debut': self.today.isoformat()}
        first = self.client.post(reverse('v1:attribution-list'), payload, format='json')
        self.assertEqual(first.status_code, 201, first.data)
        second = self.client.post(reverse('v1:attribution-list'), payload, format='json')
        self.assertEqual(second.status_code, 201, second.data)
        self.assertEqual(Attribution.objects.filter(actif=asset, date_fin=None).count(), 1)
        asset.refresh_from_db()
        self.assertEqual(asset.statut, Actif.Statut.ATTRIBUE)
        closed = self.client.post(reverse('v1:attribution-cloturer', args=[second.data['id']]),
                                  {}, format='json')
        self.assertEqual(closed.status_code, 200, closed.data)
        asset.refresh_from_db()
        self.assertEqual(asset.statut, Actif.Statut.EN_STOCK)

    def test_assignment_return_accepts_iso_date(self):
        asset = self.create_asset()
        assigned = self.client.post(reverse('v1:attribution-list'), {
            'actif': str(asset.pk), 'user': str(self.employee.pk),
            'date_debut': self.today.isoformat(),
        }, format='json')
        self.assertEqual(assigned.status_code, 201, assigned.data)
        response = self.client.post(reverse('v1:attribution-cloturer', args=[assigned.data['id']]),
                                    {'date_fin': self.today.isoformat()}, format='json')
        self.assertEqual(response.status_code, 200, response.data)

    def test_encrypted_license_round_trip(self):
        asset = self.create_asset()
        licence = Licence.objects.create(nom_logiciel='PG test', editeur='Test',
            date_expiration=self.today, cle_licence='PG-SECRET-LICENSE', actif=asset)
        with connection.cursor() as cursor:
            cursor.execute('SELECT cle_licence FROM assets_licence WHERE id = %s', [licence.pk])
            self.assertNotEqual(cursor.fetchone()[0], 'PG-SECRET-LICENSE')
        licence.refresh_from_db()
        self.assertEqual(licence.cle_licence, 'PG-SECRET-LICENSE')

    def test_invalid_return_date_leaves_assignment_open(self):
        asset = self.create_asset()
        assigned = self.client.post(reverse('v1:attribution-list'), {
            'actif': str(asset.pk), 'user': str(self.employee.pk),
            'date_debut': self.today.isoformat(),
        }, format='json')
        self.assertEqual(assigned.status_code, 201, assigned.data)
        url = reverse('v1:attribution-cloturer', args=[assigned.data['id']])
        for date_fin in ['not-a-date', (self.today - timedelta(days=1)).isoformat()]:
            response = self.client.post(url, {'date_fin': date_fin}, format='json')
            self.assertEqual(response.status_code, 400, response.data)
        self.assertIsNone(Attribution.objects.get(pk=assigned.data['id']).date_fin)
        asset.refresh_from_db()
        self.assertEqual(asset.statut, Actif.Statut.ATTRIBUE)

    def test_mfa_authentication_and_logout(self):
        self.admin.generate_mfa_secret()
        self.admin.mfa_enabled = True
        self.admin.save()
        self.admin.refresh_from_db()
        self.client.credentials()
        payload = {'email': self.admin.email, 'password': self.password}
        challenge = self.client.post(reverse('v1:token_obtain_pair'), payload, format='json')
        self.assertTrue(challenge.data['requires_mfa'])
        self.assertNotIn('access', challenge.data)
        payload['mfa_token'] = pyotp.TOTP(self.admin.mfa_secret).now()
        login = self.client.post(reverse('v1:token_obtain_pair'), payload, format='json')
        self.assertEqual(login.status_code, 200, login.data)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + login.data['access'])
        self.assertEqual(self.client.get(reverse('v1:me')).status_code, 200)
        logout = self.client.post(reverse('v1:logout'), {'refresh': login.data['refresh']}, format='json')
        self.assertEqual(logout.status_code, 200, logout.data)
        self.client.credentials()
        replay = self.client.post(reverse('v1:token_refresh'), {'refresh': login.data['refresh']}, format='json')
        self.assertEqual(replay.status_code, 401)

    def test_production_readiness_and_https_redirect(self):
        client = Client(HTTP_HOST='127.0.0.1')
        self.assertEqual(client.get('/healthz/').status_code, 200)
        self.assertEqual(client.get('/api/v1/actifs/').status_code, 301)
