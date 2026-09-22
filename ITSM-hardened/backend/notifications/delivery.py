"""Shared multipart delivery with durable outcomes and no secret-bearing errors."""
import logging
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone
from .models import EmailLog

logger = logging.getLogger('sigai.audit')


def deliver(email_log, context):
    # Atomic claim: overlapping workers can never send the same queued row twice.
    if not EmailLog.objects.filter(pk=email_log.pk, status='pending').update(status='sending'):
        return False
    try:
        context = {'site_name': settings.SITE_NAME, 'site_url': settings.SITE_URL, **context}
        text = render_to_string(f'notifications/email/{email_log.template}.txt', context)
        html = render_to_string(f'notifications/email/{email_log.template}.html', context)
        message = EmailMultiAlternatives(email_log.subject, text, settings.DEFAULT_FROM_EMAIL,
                                         [email_log.recipient])
        message.attach_alternative(html, 'text/html')
        if message.send(fail_silently=False) != 1:
            raise RuntimeError('Email backend did not accept the message')
    except Exception as exc:
        # SMTP exceptions can contain addresses, credentials or message content.
        EmailLog.objects.filter(pk=email_log.pk).update(status='failed', error_message=type(exc).__name__)
        logger.warning('Email delivery failed: log_id=%s error_type=%s', email_log.pk, type(exc).__name__)
        return False
    EmailLog.objects.filter(pk=email_log.pk).update(status='sent', sent_at=timezone.now(), error_message='')
    logger.info('Email accepted by backend: log_id=%s', email_log.pk)
    return True
