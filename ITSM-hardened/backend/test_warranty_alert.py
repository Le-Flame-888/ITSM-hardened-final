import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from django.contrib.auth import get_user_model
from notifications.services import WarrantyExpirationService
from notifications.models import Notification, NotificationPreference, EmailLog

User = get_user_model()

# Get the first user
user = User.objects.first()
if not user:
    print("No users found in database. Please create a user first.")
    exit(1)

print(f"Testing warranty expiration alert for user: {user.email}")

# Ensure user has email enabled for warranty expiration
preferences, created = NotificationPreference.objects.get_or_create(
    user=user,
    defaults={
        'email_enabled': True,
        'warranty_expiration': True,
    }
)
preferences.warranty_expiration = True
preferences.email_enabled = True
preferences.save()
print(f"Warranty expiration alerts enabled: {preferences.warranty_expiration}")

# Trigger warranty check
print("\nTriggering warranty expiration check...")
result = WarrantyExpirationService.check_warranty_expiration(days_threshold=30)
print(f"Check result: {result}")

# Check recent email logs
print(f"\nChecking recent email logs...")
email_logs = EmailLog.objects.filter(recipient=user.email, template='warranty_expiration').order_by('-created_at')[:5]
print(f"Recent warranty expiration emails for {user.email}: {email_logs.count()}")

for log in email_logs:
    print(f"  - Subject: {log.subject}")
    print(f"  - Status: {log.status}")
    print(f"  - Sent at: {log.sent_at}")
    if log.metadata:
        print(f"  - Metadata: {log.metadata}")
    print()

print("\nDone!")
