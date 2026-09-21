# SMTP Configuration Guide for Server Deployment

## Overview
This guide explains how to configure SMTP email settings when deploying SIGAI to the production server.

## Current Status
- ✅ Email notification system fully functional
- ✅ Using console backend for development (prints emails to terminal)
- ✅ All email templates created and tested
- ✅ Email logging system working

## Server Deployment Steps

### 1. Gather SMTP Credentials
Obtain the following from your IT department:
- **SMTP Host**: e.g., smtp.gmail.com, smtp.office365.com, or your organization's SMTP server
- **SMTP Port**: Typically 587 (TLS) or 465 (SSL)
- **SMTP Username**: Email address or service account
- **SMTP Password**: Password or app-specific password
- **From Email**: Email address that will appear as sender
- **Use TLS/SSL**: Usually True for modern providers

### 2. Configure Environment Variables
On the server, set these environment variables:

```bash
# Email Configuration
export EMAIL_HOST="your.smtp.server.com"
export EMAIL_PORT="587"
export EMAIL_HOST_USER="noreply@yourdomain.com"
export EMAIL_HOST_PASSWORD="your_password"
export EMAIL_USE_TLS="True"
export DEFAULT_FROM_EMAIL="noreply@yourdomain.com"
export SITE_NAME="SIGAI"
export SITE_URL="https://your-domain.com"
```

### 3. Update Production Settings
Edit `backend/config/settings/production.py` to use environment variables:

```python
# Email Configuration
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = config('EMAIL_HOST', default='localhost')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='noreply@sigai.com')

# Site Configuration
SITE_NAME = config('SITE_NAME', default='SIGAI')
SITE_URL = config('SITE_URL', default='https://actifs.ministere.ma')
```

### 4. Test SMTP Connection
After deployment, test the email system:

```bash
cd backend
python manage.py shell
```

Then run:
```python
from notifications.services import NotificationService
from django.contrib.auth import get_user_model

User = get_user_model()
user = User.objects.first()

NotificationService.create_notification(
    user=user,
    notification_type='system_update',
    title='SMTP Test',
    message='Testing email configuration on production server',
    priority='medium',
    link='/dashboard'
)
```

### 5. Verify Email Logs
Check Django admin at `/admin/`:
- Navigate to Email logs section
- Verify status is "sent"
- Check sent_at timestamp

## Common SMTP Providers

### Gmail
- Host: smtp.gmail.com
- Port: 587
- TLS: True
- Requires App Password (not regular password)

### Outlook/Office 365
- Host: smtp.office365.com
- Port: 587
- TLS: True

### Custom SMTP Server
- Use your organization's provided SMTP details
- Usually requires authentication

## Troubleshooting

### Emails not sending
- Check firewall allows SMTP port (587 or 465)
- Verify credentials are correct
- Check if SMTP server requires SSL instead of TLS

### Authentication errors
- Verify username/password
- For Gmail, use App Password not regular password
- Check if account has 2FA enabled

### Connection timeout
- Check network connectivity
- Verify SMTP host is reachable
- Check if port is blocked by firewall

## Security Notes

- ⚠️ Never commit SMTP credentials to version control
- ⚠️ Use environment variables or secrets management
- ⚠️ Use dedicated service account for emails
- ⚠️ Enable TLS/SSL for encrypted transmission
- ⚠️ Regularly rotate SMTP passwords

## Email Templates Available

The system includes templates for:
- Contract alerts
- Warranty expiration
- Asset assignments
- Asset reforms
- System updates
- Maintenance reminders

All templates are in French and include both text and HTML versions.
