from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from io import StringIO
from unittest import skipUnless
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.db import connection, connections, close_old_connections
from django.test import SimpleTestCase, TransactionTestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from assets.models import Actif, Contrat, Fournisseur
from organizations.models import Direction
from notifications.models import Notification, NotificationPreference, EmailLog
from notifications.services import (ContractAlertService, WarrantyExpirationService,
    NotificationService, process_notification_emails)

User = get_user_model()
EMAIL_SETTINGS = dict(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
                      SITE_URL='https://assets.example.test', DEFAULT_FROM_EMAIL='sigai@example.test')


@override_settings(**EMAIL_SETTINGS)
class NotificationEmailTests(APITestCase):
    def setUp(self):
        self.today = timezone.localdate()
        self.direction = Direction.objects.create(nom='Allowed')
        self.other_direction = Direction.objects.create(nom='Other')
        self.admin = User.objects.create_user(email='admin@example.test', password='SecurePass123!@#',
            nom='Admin', prenom='Test', role='super_admin', direction=self.direction)
        self.employee = User.objects.create_user(email='employee@example.test', password='SecurePass123!@#',
            nom='Employee', prenom='Test', role='employee', direction=self.direction)
        self.outside = User.objects.create_user(email='outside@example.test', password='SecurePass123!@#',
            nom='Outside', prenom='Test', role='employee', direction=self.other_direction)
        self.supplier = Fournisseur.objects.create(nom='Vendor & Co')
        self.contract = Contrat.objects.create(numero_contrat='CT-001', fournisseur=self.supplier,
            date_debut=self.today - timedelta(days=300), date_fin=self.today + timedelta(days=5), type_contrat='support')
        self.asset = Actif.objects.create(marque='Dell', modele='Latitude', numero_serie='SN-EMAIL-1',
            date_achat=self.today - timedelta(days=100), fin_garantie=self.today + timedelta(days=5),
            direction=self.direction, created_by=self.admin)
        mail.get_connection()
        mail.outbox.clear()

    def test_contract_recipient_subject_and_multipart_body(self):
        ContractAlertService.check_contract_expiration()
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(process_notification_emails(), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, [self.admin.email])
        self.assertIn('CT-001', message.subject)
        self.assertEqual(message.from_email, 'sigai@example.test')
        self.assertIn('Vendor & Co', message.body)
        self.assertIn('5 jours', message.body)
        self.assertIn('https://assets.example.test/dashboard', message.body)
        self.assertIn('Vendor &amp; Co', message.alternatives[0].content)
        self.assertEqual(message.alternatives[0].mimetype, 'text/html')
        self.assertEqual(EmailLog.objects.get().status, 'sent')
        self.assertIsNotNone(EmailLog.objects.get().sent_at)

    def test_warranty_scope_subject_and_multipart_body(self):
        WarrantyExpirationService.check_warranty_expiration()
        self.assertEqual(process_notification_emails(), 2)
        self.assertEqual({m.to[0] for m in mail.outbox}, {self.admin.email, self.employee.email})
        for message in mail.outbox:
            self.assertIn('Dell Latitude', message.subject)
            self.assertIn('SN-EMAIL-1', message.body)
            self.assertIn('5 jours', message.body)
            self.assertIn('https://assets.example.test/garanties-pv', message.body)
            self.assertIn('SN-EMAIL-1', message.alternatives[0].content)

    def test_repeat_checks_and_worker_runs_do_not_duplicate(self):
        for _ in range(3):
            ContractAlertService.check_contract_expiration()
            WarrantyExpirationService.check_warranty_expiration()
            process_notification_emails()
        self.assertEqual(Notification.objects.count(), 3)
        self.assertEqual(EmailLog.objects.count(), 3)
        self.assertEqual(len(mail.outbox), 3)

    def test_changed_expiration_is_a_new_event(self):
        ContractAlertService.check_contract_expiration()
        self.contract.date_fin += timedelta(days=1)
        self.contract.save()
        ContractAlertService.check_contract_expiration()
        process_notification_emails()
        self.assertEqual(len(mail.outbox), 2)

    def test_threshold_and_expired_items(self):
        self.contract.date_fin = self.today - timedelta(days=1)
        self.contract.save()
        self.asset.fin_garantie = self.today + timedelta(days=31)
        self.asset.save()
        ContractAlertService.check_contract_expiration()
        WarrantyExpirationService.check_warranty_expiration()
        self.assertEqual(Notification.objects.count(), 0)

    def test_disabled_category_suppresses_in_app_and_email(self):
        NotificationPreference.objects.create(user=self.admin, contract_alerts=False, warranty_expiration=False)
        NotificationPreference.objects.create(user=self.employee, warranty_expiration=False)
        ContractAlertService.check_contract_expiration()
        WarrantyExpirationService.check_warranty_expiration()
        self.assertEqual(Notification.objects.count(), 0)
        self.assertEqual(process_notification_emails(), 0)

    def test_email_opt_out_keeps_in_app_and_logs_skipped(self):
        NotificationPreference.objects.create(user=self.admin, email_enabled=False)
        ContractAlertService.check_contract_expiration()
        self.assertEqual(Notification.objects.count(), 1)
        self.assertEqual(process_notification_emails(), 0)
        self.assertEqual(EmailLog.objects.get().status, 'skipped')

    def test_legacy_preferences_are_respected(self):
        self.admin.email_notifications = False
        self.admin.save()
        self.employee.warranty_alerts = False
        self.employee.save()
        ContractAlertService.check_contract_expiration()
        WarrantyExpirationService.check_warranty_expiration()
        self.assertEqual(process_notification_emails(), 0)
        self.assertEqual(Notification.objects.filter(user=self.employee).count(), 0)

    def test_preferences_rechecked_before_delivery(self):
        ContractAlertService.check_contract_expiration()
        NotificationPreference.objects.filter(user=self.admin).update(email_enabled=False)
        self.assertEqual(process_notification_emails(), 0)
        self.assertEqual(EmailLog.objects.get().status, 'skipped')

    def test_inactive_users_not_notified(self):
        self.admin.is_active = False
        self.admin.save()
        ContractAlertService.check_contract_expiration()
        self.assertEqual(Notification.objects.count(), 0)

    def test_role_change_before_delivery_suppresses_contract_email(self):
        ContractAlertService.check_contract_expiration()
        self.admin.role = 'employee'
        self.admin.save()
        self.assertEqual(process_notification_emails(), 0)
        self.assertEqual(EmailLog.objects.get().status, 'skipped')

    def test_direction_change_before_delivery_suppresses_warranty_email(self):
        WarrantyExpirationService.check_warranty_expiration()
        self.employee.direction = self.other_direction
        self.employee.save()
        self.assertEqual(process_notification_emails(), 1)
        self.assertEqual(mail.outbox[0].to, [self.admin.email])

    def test_exception_logged_without_secrets_and_no_automatic_resend(self):
        ContractAlertService.check_contract_expiration()
        with patch('notifications.delivery.EmailMultiAlternatives.send', side_effect=OSError('smtp-password-secret')):
            self.assertEqual(process_notification_emails(), 0)
        log = EmailLog.objects.get()
        self.assertEqual(log.status, 'failed')
        self.assertEqual(log.error_message, 'OSError')
        self.assertIsNone(log.sent_at)
        ContractAlertService.check_contract_expiration()
        self.assertEqual(process_notification_emails(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_zero_send_count_is_a_failure(self):
        ContractAlertService.check_contract_expiration()
        with patch('notifications.delivery.EmailMultiAlternatives.send', return_value=0):
            self.assertEqual(process_notification_emails(), 0)
        self.assertEqual(EmailLog.objects.get().status, 'failed')

    def test_template_error_is_a_logged_failure(self):
        ContractAlertService.check_contract_expiration()
        with patch('notifications.delivery.render_to_string', side_effect=ValueError('template failure')):
            self.assertEqual(process_notification_emails(), 0)
        self.assertEqual(EmailLog.objects.get().status, 'failed')

    def test_sending_state_is_not_automatically_retried(self):
        ContractAlertService.check_contract_expiration()
        EmailLog.objects.update(status='sending')
        self.assertEqual(process_notification_emails(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_alert_trigger_authorization_for_all_roles(self):
        for endpoint in ['v1:alert-check-contracts', 'v1:alert-check-warranties']:
            self.client.force_authenticate(None)
            self.assertEqual(self.client.post(reverse(endpoint)).status_code, 401)
            for role in ['employee', 'it_operator', 'service_manager', 'auditor']:
                self.employee.role = role
                self.employee.save()
                self.client.force_authenticate(self.employee)
                self.assertEqual(self.client.post(reverse(endpoint)).status_code, 403)
            for role in ['it_admin', 'super_admin']:
                self.admin.role = role
                self.admin.save()
                self.client.force_authenticate(self.admin)
                self.assertEqual(self.client.post(reverse(endpoint)).status_code, 200)
        self.assertEqual(len(mail.outbox), 0)

    def test_alert_threshold_validation(self):
        self.client.force_authenticate(self.admin)
        for value in [-1, 0, 366, 'abc', None]:
            self.assertEqual(self.client.post(reverse('v1:alert-check-contracts'),
                             {'days_threshold': value}, format='json').status_code, 400)

    def test_preference_endpoint_rejects_invalid_boolean(self):
        self.client.force_authenticate(self.employee)
        response = self.client.patch(reverse('v1:notification-preference-update-preferences'),
                                     {'email_enabled': 'not-a-boolean'}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_scheduler_command_is_repeatable(self):
        for _ in range(2):
            call_command('process_notifications', stdout=StringIO())
        self.assertEqual(len(mail.outbox), 3)
        self.assertEqual(Notification.objects.count(), 3)

    def test_no_new_lifecycle_event_triggers(self):
        # Fixtures create assets; the scheduled command only emits the two established alert types.
        self.assertFalse(Notification.objects.exists())
        call_command('process_notifications', stdout=StringIO())
        self.assertEqual(set(Notification.objects.values_list('notification_type', flat=True)),
                         {'contract_alert', 'warranty_expiration'})


@skipUnless(connection.vendor == 'postgresql', 'PostgreSQL concurrency verification')
@override_settings(**EMAIL_SETTINGS)
class NotificationConcurrencyTests(TransactionTestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='concurrent@example.test', nom='Thread', prenom='Test', role='super_admin')
        NotificationPreference.objects.create(user=self.user)
        mail.get_connection()
        mail.outbox.clear()

    def test_concurrent_enqueue_and_delivery_are_deduplicated(self):
        def work(_):
            close_old_connections()
            try:
                notification = NotificationService.create_notification(self.user, 'contract_alert',
                    'Concurrent alert', 'Test', metadata={'days_left': 3}, dedupe_key='a' * 64)
                return NotificationService.send_email_notification(notification)
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(work, range(2)))
        self.assertEqual(sum(results), 1)
        self.assertEqual(Notification.objects.count(), 1)
        self.assertEqual(EmailLog.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)


class ProductionMailConfigurationTests(SimpleTestCase):
    def check_config(self, **overrides):
        import os
        import subprocess
        import sys
        env = {**os.environ, 'SECRET_KEY': 's' * 64, 'JWT_SIGNING_KEY': 'j' * 64,
               'FERNET_KEY': 'test-configuration-key', 'DB_PASSWORD': 'test-only',
               'SITE_URL': 'https://assets.example.test',
               'EMAIL_BACKEND': 'django.core.mail.backends.smtp.EmailBackend',
               'EMAIL_HOST': 'smtp.example.test', 'DEFAULT_FROM_EMAIL': 'sigai@example.test',
               'EMAIL_USE_TLS': 'true', 'EMAIL_USE_SSL': 'false', 'EMAIL_TIMEOUT': '15',
               **overrides}
        return subprocess.run([sys.executable, '-c', 'import config.settings.production'],
                              env=env, capture_output=True, text=True)

    def test_environment_smtp_configuration_loads_without_connecting(self):
        self.assertEqual(self.check_config().returncode, 0)

    def test_site_url_must_be_public_https_origin(self):
        for value in ['', 'http://assets.example.test', 'https://assets.example.test/path',
                      'https://user:password@assets.example.test', 'https://assets.example.test#fragment']:
            self.assertNotEqual(self.check_config(SITE_URL=value).returncode, 0)

    def test_smtp_rejects_missing_host_and_sender(self):
        self.assertNotEqual(self.check_config(EMAIL_HOST='').returncode, 0)
        self.assertNotEqual(self.check_config(DEFAULT_FROM_EMAIL='').returncode, 0)

    def test_smtp_rejects_plaintext_and_conflicting_tls(self):
        self.assertNotEqual(self.check_config(EMAIL_USE_TLS='false').returncode, 0)
        self.assertNotEqual(self.check_config(EMAIL_USE_SSL='true').returncode, 0)
        self.assertEqual(self.check_config(EMAIL_USE_TLS='false', EMAIL_USE_SSL='true').returncode, 0)

    def test_timeouts_must_be_bounded(self):
        self.assertNotEqual(self.check_config(EMAIL_TIMEOUT='0').returncode, 0)
        self.assertNotEqual(self.check_config(PASSWORD_RESET_TIMEOUT='0').returncode, 0)

    @override_settings(**EMAIL_SETTINGS)
    def test_smtp_check_refuses_test_backend(self):
        from django.core.management.base import CommandError
        with self.assertRaises(CommandError):
            call_command('check_smtp', stdout=StringIO())
