import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from django.db import connection
from notifications.models import Notification, NotificationPreference, EmailLog

# Check if tables exist
with connection.cursor() as cursor:
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'notifications_%'")
    tables = cursor.fetchall()
    print("Tables in database starting with 'notifications_':")
    for table in tables:
        print(f"  - {table[0]}")

# Try to query each model
print("\n\nChecking model counts:")
try:
    notification_count = Notification.objects.count()
    print(f"Notifications: {notification_count}")
except Exception as e:
    print(f"Notifications error: {e}")

try:
    preference_count = NotificationPreference.objects.count()
    print(f"NotificationPreferences: {preference_count}")
except Exception as e:
    print(f"NotificationPreferences error: {e}")

try:
    email_log_count = EmailLog.objects.count()
    print(f"EmailLogs: {email_log_count}")
except Exception as e:
    print(f"EmailLogs error: {e}")
