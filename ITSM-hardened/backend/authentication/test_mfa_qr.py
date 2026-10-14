import base64
import xml.etree.ElementTree as ET
from unittest.mock import patch
import pyotp
from django.db import connection
from rest_framework.test import APITestCase
from authentication.models import CustomUser
from authentication.qr import provisioning_qr_data_url


class LocalMFAEnrollmentTests(APITestCase):
    def setUp(self):
        self.admin = CustomUser.objects.create_user('mfa-admin@example.test', role='super_admin')
        self.client.force_authenticate(self.admin)

    def test_setup_returns_inline_qr_with_no_uri_and_no_store(self):
        with patch('socket.create_connection', side_effect=AssertionError('No QR network calls allowed')):
            response = self.client.post('/api/v1/auth/mfa/setup/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Cache-Control'], 'no-store')
        self.assertNotIn('provisioning_uri', response.data)
        self.admin.refresh_from_db()
        uri = self.admin.get_mfa_totp().provisioning_uri(name=self.admin.email, issuer_name='SIGAI - Ministry of Tourism')
        self.assertEqual(response.data['qr_code'], provisioning_qr_data_url(uri))
        svg = base64.b64decode(response.data['qr_code'].split(',', 1)[1]).decode()
        self.assertEqual(ET.fromstring(svg).tag, '{http://www.w3.org/2000/svg}svg')
        self.assertNotIn(response.data['secret'], svg)
        self.assertNotIn('otpauth', svg)
        self.assertNotIn('<script', svg)
        with connection.cursor() as cursor:
            cursor.execute('SELECT mfa_secret FROM authentication_customuser WHERE id = %s', [self.admin.pk.hex if connection.vendor == 'sqlite' else self.admin.pk])
            stored = cursor.fetchone()[0]
        self.assertNotEqual(stored, response.data['secret'])
        self.assertFalse(self.admin.mfa_enabled)

    def test_validates_token_and_preserves_existing_mfa(self):
        response = self.client.post('/api/v1/auth/mfa/setup/')
        token = pyotp.TOTP(response.data['secret']).now()
        self.assertEqual(self.client.post('/api/v1/auth/mfa/verify/', {'token': 'invalid'}).status_code, 400)
        self.assertEqual(self.client.post('/api/v1/auth/mfa/verify/', {'token': token}).status_code, 200)
        self.admin.refresh_from_db()
        secret = self.admin.mfa_secret
        self.assertTrue(self.admin.mfa_enabled)
        self.assertEqual(self.client.post('/api/v1/auth/mfa/setup/').status_code, 400)
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.mfa_secret, secret)
        self.assertEqual(self.client.post('/api/v1/auth/mfa/disable/', {'token': token}).status_code, 200)
        self.admin.refresh_from_db()
        self.assertFalse(self.admin.mfa_enabled)
        self.assertIsNone(self.admin.mfa_secret)

    def test_setup_requires_an_authenticated_administrator(self):
        employee = CustomUser.objects.create_user('mfa-employee@example.test', role='employee')
        self.client.force_authenticate(employee)
        self.assertEqual(self.client.post('/api/v1/auth/mfa/setup/').status_code, 403)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.post('/api/v1/auth/mfa/setup/').status_code, 401)

    def test_repeated_pending_setup_reuses_secret_and_stale_user_cannot_replace_enabled_mfa(self):
        first = self.client.post('/api/v1/auth/mfa/setup/')
        second = self.client.post('/api/v1/auth/mfa/setup/')
        self.assertEqual(first.data['secret'], second.data['secret'])
        stale = CustomUser.objects.get(pk=self.admin.pk)
        token = pyotp.TOTP(first.data['secret']).now()
        self.assertEqual(self.client.post('/api/v1/auth/mfa/verify/', {'token': token}).status_code, 200)
        self.client.force_authenticate(stale)
        self.assertEqual(self.client.post('/api/v1/auth/mfa/setup/').status_code, 400)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.mfa_enabled)
        self.assertEqual(self.admin.mfa_secret, first.data['secret'])


from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest import skipUnless
from django.db import close_old_connections
from django.test import TransactionTestCase
from rest_framework.test import APIClient


@skipUnless(connection.vendor == 'postgresql', 'MFA row-lock concurrency requires PostgreSQL')
class ConcurrentMFAEnrollmentTests(TransactionTestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user('concurrent-mfa@example.test', role='super_admin')

    def concurrent(self, operations):
        barrier = Barrier(len(operations))
        def run(operation):
            close_old_connections()
            try:
                client = APIClient()
                client.force_authenticate(CustomUser.objects.get(pk=self.user.pk))
                barrier.wait(timeout=10)
                path, data = operation
                response = client.post('/api/v1/auth/mfa/' + path + '/', data or {}, format='json')
                return response.status_code, response.data
            finally:
                close_old_connections()
        with ThreadPoolExecutor(max_workers=len(operations)) as executor:
            return list(executor.map(run, operations))

    def test_parallel_setup_returns_same_pending_secret(self):
        results = self.concurrent([('setup', None), ('setup', None)])
        self.assertEqual([status for status, _ in results], [200, 200])
        self.assertEqual(results[0][1]['secret'], results[1][1]['secret'])

    def test_setup_racing_verification_preserves_successful_enrollment(self):
        client = APIClient()
        client.force_authenticate(self.user)
        secret = client.post('/api/v1/auth/mfa/setup/').data['secret']
        results = self.concurrent([('setup', None), ('verify', {'token': pyotp.TOTP(secret).now()})])
        self.assertIn(results[0][0], [200, 400])
        self.assertEqual(results[1][0], 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.mfa_enabled)
        self.assertEqual(self.user.mfa_secret, secret)
