# API Key Management

## Overview
This document outlines API key management for SIGAI when integrating with external services that require API keys (e.g., email services, SMS gateways, monitoring services).

## Security Principles

1. **Never commit API keys to version control**
2. **Use environment variables for all API keys**
3. **Rotate API keys regularly**
4. **Use separate keys for development and production**
5. **Implement key revocation procedures**
6. **Monitor API key usage**

## Current External Services

### Development
No external services currently require API keys in development.

### Production (Potential Services)
- Email service (e.g., SendGrid, AWS SES)
- SMS service (e.g., Twilio)
- Monitoring service (e.g., Sentry, DataDog)
- File storage (e.g., AWS S3)

## API Key Storage

### Environment Variables

Add to `.env` file (never commit to git):

```bash
# Email Service
EMAIL_API_KEY=your_sendgrid_api_key_here
EMAIL_API_URL=https://api.sendgrid.com/v3/

# SMS Service
SMS_API_KEY=your_twilio_api_key_here
SMS_ACCOUNT_SID=your_twilio_account_sid_here

# Monitoring
SENTRY_DSN=your_sentry_dsn_here
DATADOG_API_KEY=your_datadog_api_key_here

# File Storage
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_S3_BUCKET=sigai-uploads
```

### Django Settings Integration

Add to `config/settings/production.py`:

```python
# Email Service
EMAIL_API_KEY = config('EMAIL_API_KEY', default=None)
EMAIL_API_URL = config('EMAIL_API_URL', default=None)

# SMS Service
SMS_API_KEY = config('SMS_API_KEY', default=None)
SMS_ACCOUNT_SID = config('SMS_ACCOUNT_SID', default=None)

# Monitoring
SENTRY_DSN = config('SENTRY_DSN', default=None)
DATADOG_API_KEY = config('DATADOG_API_KEY', default=None)

# File Storage
AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID', default=None)
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY', default=None)
AWS_S3_BUCKET = config('AWS_S3_BUCKET', default=None)
```

## API Key Rotation Procedure

### Manual Rotation

1. **Generate new API key** in service provider dashboard
2. **Update environment variable** in production
3. **Restart application** to load new key
4. **Verify functionality** with new key
5. **Revoke old key** after verification

### Automated Rotation (Future)

Create management command `rotate_api_keys.py`:

```python
from django.core.management.base import BaseCommand
from django.conf import settings
import requests

class Command(BaseCommand):
    help = 'Rotate API keys for external services'

    def handle(self, *args, **options):
        services = {
            'email': {
                'current': settings.EMAIL_API_KEY,
                'endpoint': 'https://api.sendgrid.com/v3/api_keys',
            },
            'sms': {
                'current': settings.SMS_API_KEY,
                'endpoint': 'https://api.twilio.com/2010-04-01/Accounts',
            },
        }
        
        for service_name, config in services.items():
            self.stdout.write(f'Checking {service_name} API key...')
            
            # Verify key is still valid
            if self.verify_key(service_name, config['current']):
                self.stdout.write(self.style.SUCCESS(f'{service_name} API key is valid'))
            else:
                self.stdout.write(self.style.WARNING(f'{service_name} API key needs rotation'))
                # Implement rotation logic here
    
    def verify_key(self, service, api_key):
        # Implement service-specific verification
        return True
```

## API Key Usage Monitoring

### Track API Key Usage

Create `backend/monitoring/api_usage.py`:

```python
import logging
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger('sigai.audit')

class APIKeyMonitor:
    def __init__(self, service_name):
        self.service_name = service_name
        self.cache_key = f'api_usage_{service_name}'
    
    def track_usage(self, endpoint, status_code):
        """Track API key usage for monitoring"""
        usage_data = cache.get(self.cache_key, {
            'total_requests': 0,
            'failed_requests': 0,
            'endpoints': {},
        })
        
        usage_data['total_requests'] += 1
        
        if status_code >= 400:
            usage_data['failed_requests'] += 1
        
        if endpoint not in usage_data['endpoints']:
            usage_data['endpoints'][endpoint] = 0
        usage_data['endpoints'][endpoint] += 1
        
        # Store for 1 hour
        cache.set(self.cache_key, usage_data, 3600)
        
        # Log if failure rate is high
        if usage_data['failed_requests'] / usage_data['total_requests'] > 0.1:
            logger.warning(
                f'High failure rate for {self.service_name}: '
                f'{usage_data["failed_requests"]}/{usage_data["total_requests"]}'
            )
    
    def get_usage_stats(self):
        """Get current usage statistics"""
        return cache.get(self.cache_key, {})
```

### Alert on Anomalies

Create monitoring check:

```python
from django.core.management.base import BaseCommand
from backend.monitoring.api_usage import APIKeyMonitor

class Command(BaseCommand):
    help = 'Check API key usage for anomalies'

    def handle(self, *args, **options):
        services = ['email', 'sms', 'sentry']
        
        for service in services:
            monitor = APIKeyMonitor(service)
            stats = monitor.get_usage_stats()
            
            if stats.get('total_requests', 0) > 1000:
                self.stdout.write(
                    self.style.WARNING(
                        f'High usage for {service}: {stats["total_requests"]} requests/hour'
                    )
                )
            
            if stats.get('failed_requests', 0) > 100:
                self.stdout.write(
                    self.style.ERROR(
                        f'High failure rate for {service}: {stats["failed_requests"]} failures'
                    )
                )
```

## API Key Revocation

### Emergency Revocation

If an API key is compromised:

1. **Immediately revoke** the key in service provider dashboard
2. **Rotate to new key** using rotation procedure
3. **Audit logs** for unauthorized usage
4. **Notify security team** of potential breach
5. **Document incident** in security log

### Scheduled Revocation

For services that support key expiration:

```python
# Add to settings
API_KEY_EXPIRY_DAYS = 90

# Create management command to check expiry
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Check API key expiry'

    def handle(self, *args, **options):
        expiry_date = datetime.now() + timedelta(days=settings.API_KEY_EXPIRY_DAYS)
        self.stdout.write(f'API keys should be rotated by: {expiry_date}')
```

## Service-Specific Configuration

### SendGrid (Email)

```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.sendgrid.net'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = config('SENDGRID_API_KEY')
EMAIL_HOST_PASSWORD = config('SENDGRID_API_KEY')
DEFAULT_FROM_EMAIL = 'noreply@ministere.ma'
```

### Twilio (SMS)

```python
# settings.py
TWILIO_ACCOUNT_SID = config('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = config('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = config('TWILIO_PHONE_NUMBER')
```

### Sentry (Monitoring)

```python
# settings.py
import sentry_sdk

if SENTRY_DSN:
    sentry_sdk.init(
        dsn=SENTRY_DSN,
        traces_sample_rate=0.1,
        environment='production',
    )
```

### AWS S3 (File Storage)

```python
# settings.py
AWS_STORAGE_BUCKET_NAME = config('AWS_S3_BUCKET')
AWS_S3_REGION_NAME = 'eu-west-1'
AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY')
AWS_S3_CUSTOM_DOMAIN = f'{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com'
AWS_S3_OBJECT_PARAMETERS = {
    'CacheControl': 'max-age=86400',
}
```

## Security Best Practices

1. **Key Scope**: Use keys with minimum required permissions
2. **IP Whitelisting**: Restrict API key usage to specific IPs
3. **Rate Limits**: Configure rate limits on service provider side
4. **Key Prefix**: Use descriptive prefixes (e.g., `SIGAI_PROD_EMAIL_`)
5. **Key Length**: Use maximum allowed key length
6. **Key Rotation**: Rotate keys before expiration
7. **Key Storage**: Never log or print API keys

## Testing

### Test API Key Configuration

```python
from django.test import TestCase
from django.conf import settings

class APIKeyTestCase(TestCase):
    def test_api_keys_configured(self):
        """Test that required API keys are configured in production"""
        if not settings.DEBUG:
            self.assertIsNotNone(settings.EMAIL_API_KEY)
            self.assertIsNotNone(settings.SENTRY_DSN)
    
    def test_api_keys_not_in_dev(self):
        """Test that API keys are not required in development"""
        if settings.DEBUG:
            # API keys should be None or have test values
            pass
```

## Documentation

Maintain a spreadsheet or secure document tracking:
- Service name
- API key identifier (not the key itself)
- Creation date
- Expiration date
- Last rotation date
- Responsible team member
- Usage limits

## References

- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
- [NIST SP 800-57](https://csrc.nist.gov/publications/detail/sp/800-57-part-1/rev-5/final)
- [SendGrid API Key Security](https://sendgrid.com/docs/for-developers/sending-email/api/getting-started/api-keys/)
