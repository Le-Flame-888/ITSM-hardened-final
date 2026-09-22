import hashlib
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken

from authentication.models import PasswordResetRequest, PasswordResetToken
from notifications.models import EmailLog
from notifications.delivery import deliver

User = get_user_model()
INVALID_TOKEN = 'Lien de réinitialisation invalide ou expiré.'


def fingerprint(password):
    return salted_hmac('password-reset-state', password, algorithm='sha256').hexdigest()


def enqueue_reset(email):
    email = email.strip().lower()
    key = 'password-reset:' + salted_hmac('reset-rate', email).hexdigest()
    if cache.add(key, True, timeout=settings.PASSWORD_RESET_COOLDOWN):
        try:
            PasswordResetRequest.objects.create(email=email)
        except Exception:
            cache.delete(key)
            raise


def process_reset_requests(limit=100):
    processed = 0
    for job in PasswordResetRequest.objects.filter(status='pending').order_by('pk')[:limit]:
        if not PasswordResetRequest.objects.filter(pk=job.pk, status='pending').update(status='processing'):
            continue
        processed += 1
        # No token is created for old jobs, ambiguous duplicate-case addresses,
        # disabled accounts, or accounts that cannot authenticate with a password.
        users = list(User.objects.filter(email__iexact=job.email, is_active=True)[:2])
        if (job.created_at < timezone.now() - timedelta(minutes=10) or len(users) != 1
                or not users[0].has_usable_password()):
            job.status = 'skipped'
            job.email = ''
            job.save(update_fields=['status', 'email'])
            continue
        with transaction.atomic():
            user = User.objects.select_for_update().get(pk=users[0].pk)
            raw = secrets.token_urlsafe(32)
            now = timezone.now()
            PasswordResetToken.objects.filter(user=user, used_at=None).update(used_at=now)
            token = PasswordResetToken.objects.create(
                user=user, digest=hashlib.sha256(raw.encode()).hexdigest(),
                password_fingerprint=fingerprint(user.password),
                expires_at=now + timedelta(seconds=settings.PASSWORD_RESET_TIMEOUT),
            )
            log = EmailLog.objects.create(recipient=user.email,
                subject=f'{settings.SITE_NAME} — Réinitialisation du mot de passe',
                template='password_reset', metadata={'reset_request_id': job.pk})
        # Fragment keeps the bearer token out of HTTP access logs and Referer.
        accepted = deliver(log, {'user': user,
            'reset_url': f'{settings.SITE_URL}/reset-password#token={raw}',
            'expires_minutes': settings.PASSWORD_RESET_TIMEOUT // 60})
        if not accepted:
            PasswordResetToken.objects.filter(pk=token.pk).update(used_at=timezone.now())
        job.status = 'sent' if accepted else 'failed'
        job.email = ''
        job.save(update_fields=['status', 'email'])
    return processed


def reset_password(raw_token, new_password):
    digest = hashlib.sha256(raw_token.encode()).hexdigest()
    candidate = PasswordResetToken.objects.filter(digest=digest).first()
    if candidate is None:
        raise ValidationError(INVALID_TOKEN)
    with transaction.atomic():
        # Lock user first for all reset operations, including concurrent tokens.
        user = User.objects.select_for_update().get(pk=candidate.user_id)
        token = PasswordResetToken.objects.select_for_update().get(pk=candidate.pk)
        if (token.used_at or token.expires_at <= timezone.now() or not user.is_active
                or not constant_time_compare(token.password_fingerprint, fingerprint(user.password))):
            raise ValidationError(INVALID_TOKEN)
        validate_password(new_password, user)
        user.set_password(new_password)
        user.save(update_fields=['password'])
        PasswordResetToken.objects.filter(user=user, used_at=None).update(used_at=timezone.now())
        for outstanding in OutstandingToken.objects.filter(user=user):
            BlacklistedToken.objects.get_or_create(token=outstanding)
