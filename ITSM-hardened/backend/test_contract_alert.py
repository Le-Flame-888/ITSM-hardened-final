import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from django.contrib.auth import get_user_model
from notifications.services import ContractAlertService
from notifications.models import Notification, NotificationPreference, EmailLog

User = get_user_model()

# Get the first user
user = User.objects.first()
if not user:
    print("No users found in database. Please create a user first.")
    exit(1)

print(f"Testing contract alert for user: {user.email}")

# Ensure user has email enabled for contract alerts
preferences, created = NotificationPreference.objects.get_or_create(
    user=user,
    defaults={
        'email_enabled': True,
        'contract_alerts': True,
    }
)
preferences.contract_alerts = True
preferences.email_enabled = True
preferences.save()
print(f"Contract alerts enabled: {preferences.contract_alerts}")

# Trigger contract check
print("\nTriggering contract expiration check...")
result = ContractAlertService.check_contract_expiration(days_threshold=30)
print(f"Check result: {result}")

# Check recent email logs
print(f"\nChecking recent email logs...")
email_logs = EmailLog.objects.filter(recipient=user.email, template='contract_alert').order_by('-created_at')[:5]
print(f"Recent contract alert emails for {user.email}: {email_logs.count()}")

for log in email_logs:
    print(f"  - Subject: {log.subject}")
    print(f"  - Status: {log.status}")
    print(f"  - Sent at: {log.sent_at}")
    if log.metadata:
        print(f"  - Metadata: {log.metadata}")
    print()

print("\nDone!")
