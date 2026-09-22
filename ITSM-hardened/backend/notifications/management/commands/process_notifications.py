import logging
import time
from django.core.management.base import BaseCommand, CommandError
from django.db import close_old_connections, connection
from authentication.password_reset import process_reset_requests
from notifications.services import (
    ContractAlertService, WarrantyExpirationService, process_notification_emails,
)

logger = logging.getLogger('sigai.audit')


class Command(BaseCommand):
    help = 'Process queued reset emails and expiration alerts; safe for overlapping schedulers.'

    def add_arguments(self, parser):
        parser.add_argument('--loop', action='store_true')
        parser.add_argument('--interval', type=int, default=30)
        parser.add_argument('--alert-interval', type=int, default=3600)
        parser.add_argument('--days-threshold', type=int, default=30)
        parser.add_argument('--limit', type=int, default=100)

    def handle(self, *args, **options):
        if (options['interval'] < 1 or options['alert_interval'] < 1
                or not 1 <= options['days_threshold'] <= 365 or not 1 <= options['limit'] <= 1000):
            raise CommandError('Invalid worker interval, threshold or limit.')
        next_alert = 0
        while True:
            try:
                if not connection.in_atomic_block:
                    close_old_connections()
                process_reset_requests(options['limit'])
                if time.monotonic() >= next_alert:
                    ContractAlertService.check_contract_expiration(options['days_threshold'])
                    WarrantyExpirationService.check_warranty_expiration(options['days_threshold'])
                    next_alert = time.monotonic() + options['alert_interval']
                accepted = process_notification_emails(options['limit'])
                self.stdout.write(f'Notification batch complete; accepted emails: {accepted}')
            except Exception as exc:
                logger.error('Notification worker failure: %s', type(exc).__name__)
                if not options['loop']:
                    raise CommandError(type(exc).__name__) from None
            if not options['loop']:
                return
            time.sleep(options['interval'])
