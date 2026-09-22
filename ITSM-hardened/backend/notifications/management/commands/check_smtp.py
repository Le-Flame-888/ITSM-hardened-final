from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django.core.mail import get_connection, EmailMultiAlternatives
from django.core.validators import validate_email


class Command(BaseCommand):
    help = 'Verify configured SMTP connection/authentication; optionally send to an explicitly chosen recipient.'

    def add_arguments(self, parser):
        parser.add_argument('--to', help='Explicit recipient for an optional SMTP smoke-test message')

    def handle(self, *args, **options):
        if settings.EMAIL_BACKEND != 'django.core.mail.backends.smtp.EmailBackend':
            raise CommandError('SMTP backend is not configured; refusing to report an SMTP test.')
        try:
            with get_connection() as connection:
                if options['to']:
                    validate_email(options['to'])
                    message = EmailMultiAlternatives('SIGAI SMTP verification',
                        'SMTP verification requested by the operator.', settings.DEFAULT_FROM_EMAIL,
                        [options['to']], connection=connection)
                    message.attach_alternative('<p>SMTP verification requested by the operator.</p>', 'text/html')
                    if message.send() != 1:
                        raise RuntimeError('No message accepted')
        except Exception as exc:
            raise CommandError(f'SMTP verification failed ({type(exc).__name__}).') from None
        self.stdout.write('SMTP connection/authentication succeeded.' +
                          (' Message accepted by SMTP server; inbox delivery not confirmed.' if options['to'] else ' No message sent.'))
