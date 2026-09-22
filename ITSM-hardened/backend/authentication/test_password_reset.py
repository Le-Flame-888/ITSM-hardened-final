import hashlib
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from io import StringIO
from unittest import skipUnless
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import connection, connections, close_old_connections
from django.test import TransactionTestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from authentication.models import PasswordResetRequest, PasswordResetToken
from authentication.password_reset import enqueue_reset, process_reset_requests, reset_password
from notifications.models import EmailLog, NotificationPreference

User = get_user_model()
EMAIL_SETTINGS = dict(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
                      SITE_URL='https://assets.example.test', DEFAULT_FROM_EMAIL='sigai@example.test')


@override_settings(**EMAIL_SETTINGS)
class PasswordResetTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(email='recovery@example.test', password='OriginalPass123!@#',
                                             nom='Reset', prenom='Test', role='employee')
        self.request_url = reverse('v1:password_reset')
        self.confirm_url = reverse('v1:password_reset_confirm')
        self.new_password = 'NewSecurePass123!@#'
        mail.get_connection()
        mail.outbox.clear()

    def request_reset(self, email=None, **extra):
        return self.client.post(self.request_url, {'email': email or self.user.email}, format='json', **extra)

    def issue(self):
        cache.clear()
        self.assertEqual(self.request_reset().status_code, 200)
        self.assertEqual(process_reset_requests(), 1)
        return re.search(r'#token=([A-Za-z0-9_-]{43})', mail.outbox[-1].body).group(1)

    def confirm(self, token, password=None):
        password = password or self.new_password
        return self.client.post(self.confirm_url, {'token': token, 'new_password': password,
                                'confirm_password': password}, format='json')

    @override_settings(ALLOWED_HOSTS=['evil.example.test', 'testserver'])
    def test_recipient_subject_text_html_and_trusted_origin(self):
        self.assertEqual(self.request_reset(HTTP_HOST='evil.example.test').status_code, 200)
        self.assertEqual(len(mail.outbox), 0)  # No account lookup/SMTP in web request.
        process_reset_requests()
        message = mail.outbox[0]
        self.assertEqual(message.to, [self.user.email])
        self.assertEqual(message.from_email, 'sigai@example.test')
        self.assertIn('SIGAI', message.subject)
        self.assertIn('https://assets.example.test/reset-password#token=', message.body)
        self.assertIn('60 minutes', message.body)
        self.assertEqual(message.alternatives[0].mimetype, 'text/html')
        self.assertIn('https://assets.example.test/reset-password#token=', message.alternatives[0].content)
        self.assertNotIn('evil.example.test', message.body)
        self.assertEqual(EmailLog.objects.get().status, 'sent')

    def test_existing_unknown_inactive_unusable_have_identical_responses(self):
        disabled = User.objects.create_user(email='disabled@example.test', password='OriginalPass123!@#',
                                           nom='Disabled', prenom='User', is_active=False)
        unusable = User.objects.create_user(email='unusable@example.test', nom='No', prenom='Password')
        responses = [self.request_reset(email) for email in
                     [self.user.email, 'unknown@example.test', disabled.email, unusable.email]]
        self.assertTrue(all(r.status_code == 200 for r in responses))
        self.assertTrue(all(r.data == responses[0].data for r in responses))
        self.assertEqual(PasswordResetRequest.objects.count(), 4)
        process_reset_requests()
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(PasswordResetToken.objects.count(), 1)

    def test_request_does_not_query_accounts(self):
        with patch('authentication.password_reset.User.objects.filter', side_effect=AssertionError('Account lookup')):
            self.assertEqual(self.request_reset().status_code, 200)

    def test_hash_only_storage_and_single_use(self):
        token = self.issue()
        record = PasswordResetToken.objects.get()
        self.assertEqual(record.digest, hashlib.sha256(token.encode()).hexdigest())
        self.assertNotIn(token, str(EmailLog.objects.get().metadata))
        self.assertEqual(self.confirm(token).status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(self.new_password))
        self.assertEqual(self.confirm(token).status_code, 400)
        record.refresh_from_db()
        self.assertIsNotNone(record.used_at)

    def test_expired_and_invalid_tokens(self):
        token = self.issue()
        PasswordResetToken.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        expired = self.confirm(token)
        invalid = self.confirm('x' * 43)
        self.assertEqual(expired.status_code, 400)
        self.assertEqual(invalid.data, expired.data)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('OriginalPass123!@#'))

    def test_reissue_invalidates_older_token(self):
        first = self.issue()
        second = self.issue()
        self.assertNotEqual(first, second)
        self.assertEqual(self.confirm(first).status_code, 400)
        self.assertEqual(self.confirm(second).status_code, 200)

    def test_password_changed_elsewhere_invalidates_token(self):
        token = self.issue()
        self.user.set_password('ChangedElsewhere123!')
        self.user.save()
        self.assertEqual(self.confirm(token).status_code, 400)

    def test_password_policy_and_confirmation_preserve_valid_token(self):
        token = self.issue()
        self.assertEqual(self.confirm(token, 'weak').status_code, 400)
        response = self.client.post(self.confirm_url, {'token': token, 'new_password': self.new_password,
                                   'confirm_password': 'DifferentPassword123!'}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.confirm(token).status_code, 200)

    def test_disabled_user_cannot_consume_token(self):
        token = self.issue()
        self.user.is_active = False
        self.user.save()
        self.assertEqual(self.confirm(token).status_code, 400)

    def test_transactional_recovery_ignores_optional_notification_preferences(self):
        self.user.email_notifications = False
        self.user.save()
        NotificationPreference.objects.create(user=self.user, email_enabled=False)
        self.issue()
        self.assertEqual(len(mail.outbox), 1)

    def test_smtp_failure_is_private_logged_and_token_invalidated(self):
        response = self.request_reset()
        with patch('notifications.delivery.EmailMultiAlternatives.send', side_effect=OSError('secret password token')):
            process_reset_requests()
        self.assertEqual(response.status_code, 200)
        log = EmailLog.objects.get()
        self.assertEqual(log.status, 'failed')
        self.assertEqual(log.error_message, 'OSError')
        self.assertIsNotNone(PasswordResetToken.objects.get().used_at)
        self.assertEqual(process_reset_requests(), 0)

    def test_old_queued_request_does_not_send(self):
        self.request_reset()
        PasswordResetRequest.objects.update(created_at=timezone.now() - timedelta(minutes=11))
        process_reset_requests()
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(PasswordResetToken.objects.count(), 0)

    def test_request_ip_throttle(self):
        for index in range(5):
            self.assertEqual(self.request_reset(f'unknown{index}@example.test').status_code, 200)
        self.assertEqual(self.request_reset().status_code, 429)

    def test_per_address_cooldown_across_ips_and_case(self):
        self.request_reset()
        self.request_reset(self.user.email.upper(), REMOTE_ADDR='192.0.2.10')
        self.assertEqual(PasswordResetRequest.objects.count(), 1)
        cache.clear()
        self.request_reset()
        self.assertEqual(PasswordResetRequest.objects.count(), 2)

    def test_confirmation_ip_throttle(self):
        for _ in range(20):
            self.assertEqual(self.confirm('z' * 43).status_code, 400)
        self.assertEqual(self.confirm('z' * 43).status_code, 429)

    def test_reset_revokes_existing_access_and_refresh(self):
        refresh = RefreshToken.for_user(self.user)
        access = str(refresh.access_token)
        token = self.issue()
        self.assertEqual(self.confirm(token).status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + access)
        self.assertEqual(self.client.get(reverse('v1:me')).status_code, 401)
        self.client.credentials()
        response = self.client.post(reverse('v1:token_refresh'), {'refresh': str(refresh)}, format='json')
        self.assertEqual(response.status_code, 401)
        response = self.client.post(reverse('v1:token_obtain_pair'),
            {'email': self.user.email, 'password': self.new_password}, format='json')
        self.assertEqual(response.status_code, 200)

    def test_public_reset_ignores_stale_bearer_token(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid')
        self.assertEqual(self.request_reset().status_code, 200)


@skipUnless(connection.vendor == 'postgresql', 'PostgreSQL concurrency verification')
@override_settings(**EMAIL_SETTINGS)
class PasswordResetConcurrencyTests(TransactionTestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(email='race@example.test', password='OriginalPass123!@#',
                                             nom='Race', prenom='Test')
        mail.get_connection()
        mail.outbox.clear()

    def test_two_workers_claim_one_request(self):
        enqueue_reset(self.user.email)
        def work(_):
            close_old_connections()
            try:
                return process_reset_requests()
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(work, range(2)))
        self.assertEqual(sum(results), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_concurrent_token_consumption_succeeds_once(self):
        enqueue_reset(self.user.email)
        process_reset_requests()
        token = re.search(r'#token=([A-Za-z0-9_-]{43})', mail.outbox[0].body).group(1)
        def work(_):
            close_old_connections()
            try:
                reset_password(token, 'ConcurrentPass123!')
                return True
            except ValidationError:
                return False
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(work, range(2)))
        self.assertEqual(sorted(results), [False, True])
