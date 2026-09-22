from rest_framework import viewsets, status, serializers, throttling
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from authentication.permissions import IsAdminUser

from .models import Notification, NotificationPreference
from .services import NotificationService, ContractAlertService, WarrantyExpirationService

User = get_user_model()


class NotificationViewSet(viewsets.ViewSet):
    """ViewSet for managing user notifications"""
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """Get all notifications for the current user"""
        notifications = NotificationService.get_user_notifications(request.user)
        
        data = [{
            'id': str(notification.id),
            'type': notification.notification_type,
            'title': notification.title,
            'message': notification.message,
            'priority': notification.priority,
            'status': notification.status,
            'link': notification.link,
            'created_at': notification.created_at.isoformat(),
            'read_at': notification.read_at.isoformat() if notification.read_at else None,
            'metadata': notification.metadata
        } for notification in notifications]
        
        return Response(data)
    
    def retrieve(self, request, pk=None):
        """Get a specific notification"""
        try:
            notification = Notification.objects.get(id=pk, user=request.user)
            return Response({
                'id': str(notification.id),
                'type': notification.notification_type,
                'title': notification.title,
                'message': notification.message,
                'priority': notification.priority,
                'status': notification.status,
                'link': notification.link,
                'created_at': notification.created_at.isoformat(),
                'read_at': notification.read_at.isoformat() if notification.read_at else None,
                'metadata': notification.metadata
            })
        except Notification.DoesNotExist:
            return Response({'error': 'Notification not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['post'])
    def mark_read(self, request):
        """Mark a notification as read"""
        notification_id = request.data.get('notification_id')
        if not notification_id:
            return Response({'error': 'notification_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        success = NotificationService.mark_notification_as_read(notification_id, request.user)
        if success:
            return Response({'success': True})
        return Response({'error': 'Notification not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all notifications as read"""
        count = NotificationService.mark_all_as_read(request.user)
        return Response({'success': True, 'count': count})
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get count of unread notifications"""
        count = NotificationService.get_unread_count(request.user)
        return Response({'count': count})


class NotificationPreferenceViewSet(viewsets.ViewSet):
    """ViewSet for managing user notification preferences"""
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """Get user notification preferences"""
        preferences, _ = NotificationPreference.objects.get_or_create(user=request.user)
        
        return Response({
            'email_enabled': preferences.email_enabled,
            'contract_alerts': preferences.contract_alerts,
            'warranty_expiration': preferences.warranty_expiration,
            'asset_assignments': preferences.asset_assignments,
            'asset_reforms': preferences.asset_reforms,
            'system_updates': preferences.system_updates,
            'maintenance_reminders': preferences.maintenance_reminders,
            'daily_digest': preferences.daily_digest,
            'weekly_digest': preferences.weekly_digest
        })
    
    @action(detail=False, methods=['put', 'patch'])
    def update_preferences(self, request):
        """Update user notification preferences (collection endpoint)"""
        preferences, _ = NotificationPreference.objects.get_or_create(user=request.user)
        
        class PreferenceSerializer(serializers.ModelSerializer):
            class Meta:
                model = NotificationPreference
                exclude = ['id', 'user']
        values = PreferenceSerializer(preferences, data=request.data, partial=True)
        values.is_valid(raise_exception=True)
        for field, value in values.validated_data.items():
            setattr(preferences, field, value)

        preferences.save()
        
        return Response({
            'email_enabled': preferences.email_enabled,
            'contract_alerts': preferences.contract_alerts,
            'warranty_expiration': preferences.warranty_expiration,
            'asset_assignments': preferences.asset_assignments,
            'asset_reforms': preferences.asset_reforms,
            'system_updates': preferences.system_updates,
            'maintenance_reminders': preferences.maintenance_reminders,
            'daily_digest': preferences.daily_digest,
            'weekly_digest': preferences.weekly_digest
        })


class AlertCheckSerializer(serializers.Serializer):
    days_threshold = serializers.IntegerField(default=30, min_value=1, max_value=365)


class AlertTriggerThrottle(throttling.UserRateThrottle):
    rate = '10/hour'
    scope = 'alert_trigger'


class AlertTriggerViewSet(viewsets.ViewSet):
    """Only global administrators can enqueue organization-wide checks."""
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AlertTriggerThrottle]

    @action(detail=False, methods=['post'])
    def check_contracts(self, request):
        data = AlertCheckSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        ContractAlertService.check_contract_expiration(**data.validated_data)
        return Response({'success': True, 'message': 'Contract notifications queued'})

    @action(detail=False, methods=['post'])
    def check_warranties(self, request):
        data = AlertCheckSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        WarrantyExpirationService.check_warranty_expiration(**data.validated_data)
        return Response({'success': True, 'message': 'Warranty notifications queued'})
