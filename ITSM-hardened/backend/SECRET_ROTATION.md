# Secret Rotation Policy

## Overview
This document outlines the secret rotation policy for SIGAI to maintain security compliance and reduce the risk of credential compromise.

## Secret Types and Rotation Schedule

### 1. Database Credentials
- **Secret**: `DB_PASSWORD`
- **Rotation Frequency**: Every 90 days
- **Rotation Method**: Manual with application restart
- **Impact**: Requires application restart (~30 seconds downtime)
- **Procedure**: See below

### 2. Django Secret Key
- **Secret**: `SECRET_KEY`
- **Rotation Frequency**: Every 180 days
- **Rotation Method**: Manual with application restart
- **Impact**: Invalidates all existing sessions/tokens
- **Procedure**: See below

### 3. Fernet Encryption Key
- **Secret**: `FERNET_KEY`
- **Rotation Frequency**: Every 365 days
- **Rotation Method**: Manual with data re-encryption
- **Impact**: Requires re-encryption of sensitive fields
- **Procedure**: See below

### 4. JWT Signing Key
- **Secret**: Uses `SECRET_KEY`
- **Rotation Frequency**: Every 180 days (follows SECRET_KEY)
- **Impact**: Invalidates all existing JWT tokens
- **Note**: Tokens have 30-minute lifetime, impact is minimal

### 5. API Keys (if used)
- **Secret**: External service API keys
- **Rotation Frequency**: Per service provider recommendation
- **Rotation Method**: Manual
- **Impact**: Service-specific

## Rotation Procedures

### Database Password Rotation

```bash
# 1. Generate new secure password
NEW_PASSWORD=$(openssl rand -base64 32)

# 2. Update PostgreSQL password
psql -U postgres -d sigai -c "ALTER USER sigai_user WITH PASSWORD '${NEW_PASSWORD}';"

# 3. Update environment variable
# Edit .env file or deployment configuration
export DB_PASSWORD="${NEW_PASSWORD}"

# 4. Restart application
systemctl restart sigai-backend

# 5. Verify connectivity
python manage.py check --database default
```

### Django Secret Key Rotation

```bash
# 1. Generate new secret key
NEW_SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')

# 2. Update environment variable
export SECRET_KEY="${NEW_SECRET_KEY}"

# 3. Restart application
systemctl restart sigai-backend

# 4. Note: All existing sessions will be invalidated
# Users will need to re-authenticate
```

### Fernet Key Rotation

```python
# management command: rotate_fernet_key.py
# Run: python manage.py rotate_fernet_key

from django.core.management.base import BaseCommand
from cryptography.fernet import Fernet
from decouple import config
from assets.models import Actif

class Command(BaseCommand):
    help = 'Rotate Fernet encryption key and re-encrypt sensitive data'

    def handle(self, *args, **options):
        # Generate new key
        new_key = Fernet.generate_key()
        new_fernet = Fernet(new_key)
        
        # Get old key
        old_key = config('FERNET_KEY').encode()
        old_fernet = Fernet(old_key)
        
        # Re-encrypt sensitive fields
        for actif in Actif.objects.all():
            if actif.cle_licence:
                try:
                    decrypted = old_fernet.decrypt(actif.cle_licence.encode())
                    actif.cle_licence = new_fernet.encrypt(decrypted).decode()
                    actif.save()
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Failed to re-encrypt actif {actif.id}: {e}'))
        
        self.stdout.write(self.style.SUCCESS(f'New Fernet key: {new_key.decode()}'))
        self.stdout.write(self.style.WARNING('Update FERNET_KEY in environment variables and restart application'))
```

## Automated Rotation Setup

### Using Cron

```bash
# Add to crontab
# Database password rotation every 90 days
0 0 1 */3 * /path/to/rotate_db_password.sh

# Secret key rotation every 180 days
0 0 1 */6 * /path/to/rotate_secret_key.sh
```

### Using Systemd Timers

Create `/etc/systemd/system/sigai-rotate-db-password.service`:
```ini
[Unit]
Description=Rotate SIGAI Database Password
After=network.target postgresql.service

[Service]
Type=oneshot
ExecStart=/path/to/rotate_db_password.sh
User=root
```

Create `/etc/systemd/system/sigai-rotate-db-password.timer`:
```ini
[Unit]
Description=SIGAI Database Password Rotation Timer

[Timer]
OnCalendar=*-01-01 00:00:00
OnCalendar=*-04-01 00:00:00
OnCalendar=*-07-01 00:00:00
OnCalendar=*-10-01 00:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

## Rotation Monitoring

### Alerts
- Send email notification before rotation (7 days)
- Send email notification after rotation (success/failure)
- Log rotation events to audit log

### Verification
- Verify application connectivity after rotation
- Verify database queries work correctly
- Verify encryption/decryption operations work

## Emergency Rotation

If a secret is suspected to be compromised:

1. **Immediate Rotation**: Rotate the compromised secret immediately
2. **Incident Response**: Follow security incident response procedure
3. **Audit**: Review logs for unauthorized access
4. **Notify**: Notify security team and stakeholders
5. **Document**: Document the incident and rotation

## Compliance

This rotation policy aligns with:
- NIST Cybersecurity Framework
- CIS Controls
- OWASP recommendations
- Industry best practices

## References

- [NIST SP 800-57](https://csrc.nist.gov/publications/detail/sp/800-57-part-1/rev-5/final)
- [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html)
- [CIS Control 16](https://www.cisecurity.org/controls/cis-controls-list)
