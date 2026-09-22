"""Existing notifications, queued email delivery and idempotent expiration checks."""
import hashlib
from datetime import timedelta
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from .models import Notification, NotificationPreference, EmailLog
from .delivery import deliver

PREFERENCE_FIELDS = {
    'contract_alert': 'contract_alerts', 'warranty_expiration': 'warranty_expiration',
    'asset_assigned': 'asset_assignments', 'asset_reformed': 'asset_reforms',
    'maintenance_due': 'maintenance_reminders', 'system_update': 'system_updates',
}


def preferences_allow(user, kind, email=False):
    prefs, _ = NotificationPreference.objects.get_or_create(user=user)
    enabled = user.is_active and getattr(prefs, PREFERENCE_FIELDS.get(kind, ''), False)
    if kind == 'warranty_expiration':
        enabled = enabled and user.warranty_alerts
    if email:
        enabled = enabled and prefs.email_enabled and user.email_notifications
    return enabled


def recipient_still_authorized(notification):
    user = notification.user
    if notification.notification_type == 'contract_alert':
        return user.role in {'super_admin', 'it_admin'}
    if notification.notification_type == 'warranty_expiration':
        from assets.models import Actif
        from assets.access import scope_assets
        from rest_framework.exceptions import PermissionDenied
        try:
            return scope_assets(Actif.objects.all(), user).filter(
                pk=notification.metadata.get('asset_id')).exists()
        except (PermissionDenied, ValueError):
            return False
    return True


class NotificationService:
    @staticmethod
    @transaction.atomic
    def create_notification(user, notification_type, title, message, priority='medium',
                            link=None, metadata=None, dedupe_key=None):
        values = dict(user=user, notification_type=notification_type, title=title,
                      message=message, priority=priority, link=link, metadata=metadata or {})
        if dedupe_key:
            notification, _ = Notification.objects.get_or_create(dedupe_key=dedupe_key, defaults=values)
        else:
            notification = Notification.objects.create(**values)
        # Queue and in-app record commit together. SMTP is never run in a web request.
        EmailLog.objects.get_or_create(notification=notification, defaults={
            'recipient': user.email, 'subject': title, 'template': notification_type,
            'metadata': {'notification_id': notification.pk},
            'status': 'pending' if preferences_allow(user, notification_type, email=True) else 'skipped',
        })
        return notification

    @staticmethod
    def send_email_notification(notification):
        log, _ = EmailLog.objects.get_or_create(notification=notification, defaults={
            'recipient': notification.user.email, 'subject': notification.title,
            'template': notification.notification_type, 'metadata': {'notification_id': notification.pk}})
        # Re-check preferences at delivery time, in case they changed while queued.
        if (not preferences_allow(notification.user, notification.notification_type, email=True)
                or not recipient_still_authorized(notification)):
            EmailLog.objects.filter(pk=log.pk, status='pending').update(status='skipped')
            return False
        log.recipient = notification.user.email
        EmailLog.objects.filter(pk=log.pk, status='pending').update(recipient=log.recipient)
        return deliver(log, {'user': notification.user, 'notification': notification})

    @staticmethod
    def get_user_notifications(user, status: str = None, limit: int = 50):
        """Get notifications for a user"""
        queryset = Notification.objects.filter(user=user)
        
        if status:
            queryset = queryset.filter(status=status)
        
        return queryset[:limit]
    
    @staticmethod
    def mark_notification_as_read(notification_id: str, user) -> bool:
        """Mark a notification as read"""
        try:
            notification = Notification.objects.get(id=notification_id, user=user)
            notification.mark_as_read()
            return True
        except Notification.DoesNotExist:
            return False
    
    @staticmethod
    def mark_all_as_read(user) -> int:
        """Mark all notifications as read for a user"""
        count = Notification.objects.filter(
            user=user,
            status='unread'
        ).update(status='read', read_at=timezone.now())
        return count
    
    @staticmethod
    def get_unread_count(user) -> int:
        """Get count of unread notifications for a user"""
        return Notification.objects.filter(user=user, status='unread').count()


def process_notification_emails(limit=100):
    ids = list(EmailLog.objects.filter(status='pending', notification__isnull=False)
               .order_by('pk').values_list('notification_id', flat=True)[:limit])
    return sum(NotificationService.send_email_notification(n) for n in
               Notification.objects.filter(pk__in=ids).select_related('user').order_by('pk'))


def validate_threshold(days):
    if isinstance(days, bool) or not isinstance(days, int) or not 1 <= days <= 365:
        raise ValueError('days_threshold must be an integer between 1 and 365')
    return days


def event_key(kind, pk, expires, user):
    return hashlib.sha256(f'{kind}:{pk}:{expires.isoformat()}:{user.pk}'.encode()).hexdigest()


class ContractAlertService:
    @staticmethod
    def check_contract_expiration(days_threshold=30):
        from assets.models import Contrat
        today = timezone.localdate()
        until = today + timedelta(days=validate_threshold(days_threshold))
        count = 0
        # Matches the existing admin-only contract-alert API's access scope.
        users = get_user_model().objects.filter(is_active=True, role__in=['super_admin', 'it_admin'])
        for contract in Contrat.objects.filter(date_fin__range=(today, until)).select_related('fournisseur'):
            days_left = (contract.date_fin - today).days
            for user in users:
                if not preferences_allow(user, 'contract_alert'):
                    continue
                NotificationService.create_notification(user, 'contract_alert',
                    f'Contrat arrivant à terme : {contract.numero_contrat}',
                    f'Le contrat {contract.numero_contrat} avec {contract.fournisseur.nom} expire le {contract.date_fin}.',
                    priority='high' if days_left <= 7 else 'medium',
                    link=f'{settings.SITE_URL}/dashboard',
                    metadata={'contract_id': str(contract.pk), 'numero_contrat': contract.numero_contrat,
                              'days_left': days_left, 'fournisseur': contract.fournisseur.nom,
                              'expiration': contract.date_fin.isoformat()},
                    dedupe_key=event_key('contract', contract.pk, contract.date_fin, user))
                count += 1
        return count


class WarrantyExpirationService:
    @staticmethod
    def check_warranty_expiration(days_threshold=30):
        from assets.models import Actif
        today = timezone.localdate()
        until = today + timedelta(days=validate_threshold(days_threshold))
        count = 0
        for asset in Actif.objects.filter(fin_garantie__range=(today, until)):
            # Same global/direction boundary as assets.access.scope_assets.
            scope = Q(role__in=['super_admin', 'it_admin', 'auditor'])
            if asset.direction_id:
                scope |= Q(direction_id=asset.direction_id,
                           role__in=['it_operator', 'service_manager', 'employee'])
            users = get_user_model().objects.filter(scope, is_active=True)
            days_left = (asset.fin_garantie - today).days
            for user in users:
                if not preferences_allow(user, 'warranty_expiration'):
                    continue
                NotificationService.create_notification(user, 'warranty_expiration',
                    f'Garantie arrivant à terme : {asset.marque} {asset.modele}',
                    f'La garantie {asset.numero_serie} expire le {asset.fin_garantie}.',
                    priority='high' if days_left <= 7 else 'medium',
                    link=f'{settings.SITE_URL}/garanties-pv',
                    metadata={'asset_id': str(asset.pk), 'numero_serie': asset.numero_serie,
                              'days_left': days_left, 'marque': asset.marque, 'modele': asset.modele,
                              'expiration': asset.fin_garantie.isoformat()},
                    dedupe_key=event_key('warranty', asset.pk, asset.fin_garantie, user))
                count += 1
        return count
