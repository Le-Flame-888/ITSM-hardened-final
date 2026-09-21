from django.contrib import admin
from .models import Notification, NotificationPreference, EmailLog


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'notification_type', 'title', 'status', 'priority', 'created_at', 'read_at']
    list_filter = ['notification_type', 'status', 'priority', 'created_at']
    search_fields = ['title', 'message', 'user__username', 'user__email']
    readonly_fields = ['created_at', 'read_at']
    ordering = ['-created_at']


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'email_enabled', 'contract_alerts', 'warranty_expiration', 'asset_assignments']
    list_filter = ['email_enabled', 'contract_alerts', 'warranty_expiration']
    search_fields = ['user__username', 'user__email']


@admin.register(EmailLog)
class EmailLogAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'subject', 'template', 'status', 'sent_at', 'created_at']
    list_filter = ['status', 'template', 'created_at']
    search_fields = ['recipient', 'subject']
    readonly_fields = ['created_at', 'sent_at']
    ordering = ['-created_at']
