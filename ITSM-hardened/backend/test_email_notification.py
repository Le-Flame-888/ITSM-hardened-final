import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from django.contrib.auth import get_user_model
from notifications.services import NotificationService
from notifications.models import Notification, NotificationPreference, EmailLog

User = get_user_model()

# Get the first user
user = User.objects.first()
if not user:
    print("No users found in database. Please create a user first.")
    exit(1)

print(f"Testing email notification for user: {user.email}")

# Ensure user has email
if not user.email:
    print(f"User {user.username} has no email address. Setting a test email...")
    user.email = "test@example.com"
    user.save()

# Get or create notification preferences
preferences, created = NotificationPreference.objects.get_or_create(
    user=user,
    defaults={
        'email_enabled': True,
        'contract_alerts': True,
        'warranty_expiration': True,
        'asset_assignments': True,
        'asset_reforms': True,
        'system_updates': True,
        'maintenance_reminders': True,
    }
)
if created:
    print("Created default notification preferences")
else:
    print("Using existing notification preferences")
    print(f"Email enabled: {preferences.email_enabled}")

# Create a test notification
print("\nCreating test notification...")
notification = NotificationService.create_notification(
    user=user,
    notification_type='system_update',
    title='Test Notification',
    message='This is a test email notification from SIGAI.',
    priority='medium',
    link='/dashboard',
    metadata={'test': True}
)

print(f"Notification created: {notification.id}")
print(f"Status: {notification.status}")
print(f"Type: {notification.notification_type}")

# Check if email was sent
print(f"\nChecking email logs...")
email_logs = EmailLog.objects.filter(recipient=user.email).order_by('-created_at')[:5]
print(f"Recent email logs for {user.email}: {email_logs.count()}")

for log in email_logs:
    print(f"  - Subject: {log.subject}")
    print(f"  - Status: {log.status}")
    print(f"  - Template: {log.template}")
    print(f"  - Sent at: {log.sent_at}")
    if log.error_message:
        print(f"  - Error: {log.error_message}")
    print()

print("\nDone!")
