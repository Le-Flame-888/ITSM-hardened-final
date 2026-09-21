"""
Notification Services
Implementation of notification services for SIGAI.
"""

from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone
from typing import List, Dict, Any
import logging

from .models import Notification, NotificationPreference, EmailLog

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for managing notifications"""
    
    @staticmethod
    def create_notification(
        user,
        notification_type: str,
        title: str,
        message: str,
        priority: str = 'medium',
        link: str = None,
        metadata: Dict[str, Any] = None
    ) -> Notification:
        """Create a new notification"""
        notification = Notification.objects.create(
            user=user,
            notification_type=notification_type,
            title=title,
            message=message,
            priority=priority,
            link=link,
            metadata=metadata or {}
        )
        
        # Send email if user has preferences enabled
        NotificationService.send_email_notification(notification)
        
        return notification
    
    @staticmethod
    def send_email_notification(notification: Notification) -> bool:
        """Send email notification based on user preferences"""
        try:
            # Get user preferences
            preferences, created = NotificationPreference.objects.get_or_create(
                user=notification.user
            )
            
            if not preferences.email_enabled:
                return False
            
            # Check if this notification type is enabled
            type_mapping = {
                'contract_alert': preferences.contract_alerts,
                'warranty_expiration': preferences.warranty_expiration,
                'asset_assigned': preferences.asset_assignments,
                'asset_reformed': preferences.asset_reforms,
                'system_update': preferences.system_updates,
                'maintenance_due': preferences.maintenance_reminders,
            }
            
            if not type_mapping.get(notification.notification_type, True):
                return False
            
            # Create email log
            email_log = EmailLog.objects.create(
                recipient=notification.user.email,
                subject=notification.title,
                template=notification.notification_type,
                metadata={'notification_id': notification.id}
            )
            
            # Render email templates
            context = {
                'user': notification.user,
                'notification': notification,
                'site_name': getattr(settings, 'SITE_NAME', 'SIGAI'),
                'site_url': getattr(settings, 'SITE_URL', 'http://localhost:3000'),
            }
            
            html_content = render_to_string(
                f'notifications/email/{notification.notification_type}.html',
                context
            )
            
            text_content = render_to_string(
                f'notifications/email/{notification.notification_type}.txt',
                context
            )
            
            # Send email
            email = EmailMultiAlternatives(
                subject=notification.title,
                body=text_content,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@sigai.com'),
                to=[notification.user.email]
            )
            email.attach_alternative(html_content, 'text/html')
            
            email.send()
            
            # Update email log
            email_log.status = 'sent'
            email_log.sent_at = timezone.now()
            email_log.save()
            
            logger.info(f"Email sent to {notification.user.email} for notification {notification.id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email notification: {str(e)}")
            if 'email_log' in locals():
                email_log.status = 'failed'
                email_log.error_message = str(e)
                email_log.save()
            return False
    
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


class ContractAlertService:
    """Service for contract expiration alerts"""
    
    @staticmethod
    def check_contract_expiration(days_threshold: int = 30):
        """Check for contracts expiring within threshold"""
        from assets.models import Contrat
        from django.utils import timezone
        from datetime import timedelta
        
        threshold_date = timezone.now().date() + timedelta(days=days_threshold)
        
        expiring_contracts = Contrat.objects.filter(
            date_fin__lte=threshold_date,
            date_fin__gte=timezone.now().date()
        )
        
        for contract in expiring_contracts:
            days_left = (contract.date_fin - timezone.now().date()).days
            
            # Notify users who should receive contract alerts
            from django.contrib.auth import get_user_model
            User = get_user_model()
            
            # Get users with contract alert preferences
            users_with_alerts = User.objects.filter(
                notification_preferences__contract_alerts=True
            )
            
            for user in users_with_alerts:
                NotificationService.create_notification(
                    user=user,
                    notification_type='contract_alert',
                    title=f"Contract Expiring Soon: {contract.numero_contrat}",
                    message=f"Contract {contract.numero_contrat} with {contract.fournisseur_nom} will expire in {days_left} days on {contract.date_fin}.",
                    priority='high' if days_left <= 7 else 'medium',
                    link=f"/contracts/{contract.id}",
                    metadata={
                        'contract_id': contract.id,
                        'days_left': days_left,
                        'fournisseur': contract.fournisseur_nom
                    }
                )


class WarrantyExpirationService:
    """Service for warranty expiration alerts"""
    
    @staticmethod
    def check_warranty_expiration(days_threshold: int = 30):
        """Check for warranties expiring within threshold"""
        from assets.models import Actif
        from django.utils import timezone
        from datetime import timedelta
        
        threshold_date = timezone.now().date() + timedelta(days=days_threshold)
        
        assets_expiring = Actif.objects.filter(
            fin_garantie__lte=threshold_date,
            fin_garantie__gte=timezone.now().date()
        )
        
        for asset in assets_expiring:
            days_left = (asset.fin_garantie - timezone.now().date()).days
            
            # Notify users who should receive warranty alerts
            from django.contrib.auth import get_user_model
            User = get_user_model()
            
            users_with_alerts = User.objects.filter(
                notification_preferences__warranty_expiration=True
            )
            
            for user in users_with_alerts:
                NotificationService.create_notification(
                    user=user,
                    notification_type='warranty_expiration',
                    title=f"Warranty Expiring: {asset.marque} {asset.modele}",
                    message=f"Warranty for {asset.marque} {asset.modele} (S/N: {asset.numero_serie}) will expire in {days_left} days on {asset.fin_garantie}.",
                    priority='high' if days_left <= 7 else 'medium',
                    link=f"/assets/{asset.id}",
                    metadata={
                        'asset_id': asset.id,
                        'days_left': days_left,
                        'marque': asset.marque,
                        'modele': asset.modele
                    }
                )
