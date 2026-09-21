# Log File Integrity Checks

## Overview
This document implements log file integrity checks to ensure audit logs cannot be tampered with without detection, protecting the security audit trail.

## Threat Model

### Potential Attacks
1. **Log Tampering**: Attacker modifies log entries to hide their tracks
2. **Log Deletion**: Attacker deletes incriminating log entries
3. **Log Injection**: Attacker inserts fake log entries
4. **Log Rotation Attacks**: Attacker manipulates log rotation process

### Protection Goals
- Detect any unauthorized modifications to log files
- Detect log file deletions
- Detect log file injection
- Provide tamper-evidence for forensic analysis

## Implementation

### 1. Cryptographic Hashing

Create `backend/config/log_integrity.py`:

```python
import hashlib
import os
from pathlib import Path
from datetime import datetime
import json
from django.conf import settings
import logging

logger = logging.getLogger('sigai.audit')

class LogIntegrityChecker:
    def __init__(self, log_dir=None):
        self.log_dir = Path(log_dir or settings.LOG_DIR)
        self.integrity_file = self.log_dir / '.log_integrity.json'
        self.hash_algorithm = 'sha256'
    
    def compute_file_hash(self, file_path):
        """Compute SHA-256 hash of a file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def scan_log_files(self):
        """Scan all log files and compute their hashes"""
        log_files = list(self.log_dir.glob('*.log'))
        integrity_data = {
            'timestamp': datetime.now().isoformat(),
            'files': {}
        }
        
        for log_file in log_files:
            if log_file.name.startswith('.'):
                continue  # Skip hidden files
            
            file_hash = self.compute_file_hash(log_file)
            file_size = log_file.stat().st_size
            file_mtime = datetime.fromtimestamp(log_file.stat().st_mtime).isoformat()
            
            integrity_data['files'][log_file.name] = {
                'hash': file_hash,
                'size': file_size,
                'modified': file_mtime
            }
        
        return integrity_data
    
    def save_integrity_data(self, integrity_data):
        """Save integrity data to file"""
        with open(self.integrity_file, 'w') as f:
            json.dump(integrity_data, f, indent=2)
        
        # Set restrictive permissions
        os.chmod(self.integrity_file, 0o600)
    
    def load_integrity_data(self):
        """Load previous integrity data"""
        if not self.integrity_file.exists():
            return None
        
        with open(self.integrity_file, 'r') as f:
            return json.load(f)
    
    def verify_integrity(self):
        """Verify log file integrity against previous scan"""
        current_data = self.scan_log_files()
        previous_data = self.load_integrity_data()
        
        if not previous_data:
            logger.info('No previous integrity data found, creating baseline')
            self.save_integrity_data(current_data)
            return True
        
        violations = []
        
        for filename, current_info in current_data['files'].items():
            if filename not in previous_data['files']:
                violations.append({
                    'type': 'new_file',
                    'file': filename,
                    'message': f'New log file detected: {filename}'
                })
            else:
                previous_info = previous_data['files'][filename]
                
                if current_info['hash'] != previous_info['hash']:
                    violations.append({
                        'type': 'modified',
                        'file': filename,
                        'message': f'Log file modified: {filename}',
                        'previous_hash': previous_info['hash'],
                        'current_hash': current_info['hash']
                    })
        
        # Check for deleted files
        for filename in previous_data['files']:
            if filename not in current_data['files']:
                violations.append({
                    'type': 'deleted',
                    'file': filename,
                    'message': f'Log file deleted: {filename}'
                })
        
        if violations:
            for violation in violations:
                logger.error(f'Integrity violation: {violation}')
            
            # Save current state for next check
            self.save_integrity_data(current_data)
            return False, violations
        else:
            logger.info('Log integrity verified: no violations detected')
            self.save_integrity_data(current_data)
            return True, []
    
    def create_baseline(self):
        """Create initial integrity baseline"""
        integrity_data = self.scan_log_files()
        self.save_integrity_data(integrity_data)
        logger.info(f'Created integrity baseline for {len(integrity_data["files"])} log files')
```

### 2. Management Command

Create `backend/config/management/commands/check_log_integrity.py`:

```python
from django.core.management.base import BaseCommand
from config.log_integrity import LogIntegrityChecker
import sys

class Command(BaseCommand):
    help = 'Check log file integrity for tampering detection'

    def add_arguments(self, parser):
        parser.add_argument(
            '--create-baseline',
            action='store_true',
            help='Create initial integrity baseline',
        )
        parser.add_argument(
            '--quiet',
            action='store_true',
            help='Suppress output (for cron jobs)',
        )

    def handle(self, *args, **options):
        checker = LogIntegrityChecker()
        
        if options['create_baseline']:
            checker.create_baseline()
            if not options['quiet']:
                self.stdout.write(self.style.SUCCESS('Integrity baseline created'))
            return
        
        is_valid, violations = checker.verify_integrity()
        
        if not options['quiet']:
            if is_valid:
                self.stdout.write(self.style.SUCCESS('Log integrity verified'))
            else:
                self.stdout.write(self.style.ERROR('Integrity violations detected!'))
                for violation in violations:
                    self.stdout.write(f'  - {violation["message"]}')
        
        sys.exit(0 if is_valid else 1)
```

### 3. Automated Checks

#### Cron Job

Add to crontab:

```bash
# Check log integrity every hour
0 * * * * cd /path/to/backend && python manage.py check_log_integrity >> /var/log/sigai/integrity.log 2>&1

# Create baseline on first run (run manually)
# python manage.py check_log_integrity --create-baseline
```

#### Systemd Timer

Create `/etc/systemd/system/sigai-log-integrity.service`:

```ini
[Unit]
Description=SIGAI Log Integrity Check
After=network.target

[Service]
Type=oneshot
User=sigai
Group=sigai
WorkingDirectory=/path/to/backend
ExecStart=/path/to/venv/bin/python manage.py check_log_integrity
Environment=DJANGO_SETTINGS_MODULE=config.settings.production

[Install]
WantedBy=multi-user.target
```

Create `/etc/systemd/system/sigai-log-integrity.timer`:

```ini
[Unit]
Description=SIGAI Log Integrity Check Timer

[Timer]
OnCalendar=hourly
Persistent=true
AccuracySec=1m

[Install]
WantedBy=timers.target
```

Enable and start:
```bash
systemctl enable sigai-log-integrity.timer
systemctl start sigai-log-integrity.timer
```

### 4. Alert Integration

Modify `LogIntegrityChecker` to send alerts:

```python
class LogIntegrityChecker:
    def __init__(self, log_dir=None):
        # ... existing code ...
        self.alert_webhook = os.environ.get('INTEGRITY_ALERT_WEBHOOK')
    
    def send_alert(self, violations):
        """Send alert when integrity violations are detected"""
        if not self.alert_webhook:
            logger.warning('No alert webhook configured')
            return
        
        import requests
        
        payload = {
            'severity': 'critical',
            'title': 'Log Integrity Violation Detected',
            'violations': violations,
            'timestamp': datetime.now().isoformat(),
        }
        
        try:
            requests.post(self.alert_webhook, json=payload, timeout=10)
            logger.info('Integrity alert sent')
        except Exception as e:
            logger.error(f'Failed to send integrity alert: {e}')
    
    def verify_integrity(self):
        """Verify log file integrity with alerting"""
        # ... existing code ...
        
        if violations:
            self.send_alert(violations)
            # ... rest of code ...
```

### 5. Write-Once Logs (Advanced)

For critical audit logs, implement write-once append-only storage:

```python
import os
from pathlib import Path

class WriteOnceLogHandler:
    """Log handler that prevents modification of existing entries"""
    
    def __init__(self, log_path):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
    
    def append(self, message):
        """Append message to log (write-only)"""
        with open(self.log_path, 'a') as f:
            f.write(message + '\n')
        
        # Make file append-only (Unix only)
        try:
            os.chmod(self.log_path, 0o444)  # Read-only for owner, group, others
            # Re-open with append mode for next write
            os.chmod(self.log_path, 0o644)  # Read-write for owner
        except OSError:
            pass  # May not work on all systems
    
    def read(self):
        """Read log contents"""
        with open(self.log_path, 'r') as f:
            return f.read()
```

### 6. Remote Log Aggregation

For maximum security, send logs to remote immutable storage:

```python
import requests
import hashlib
import hmac

class RemoteLogSender:
    """Send logs to remote immutable storage with HMAC verification"""
    
    def __init__(self, endpoint_url, secret_key):
        self.endpoint_url = endpoint_url
        self.secret_key = secret_key
    
    def send_log(self, log_entry):
        """Send log entry to remote storage with HMAC"""
        # Create HMAC signature
        signature = hmac.new(
            self.secret_key.encode(),
            log_entry.encode(),
            hashlib.sha256
        ).hexdigest()
        
        payload = {
            'timestamp': datetime.now().isoformat(),
            'entry': log_entry,
            'signature': signature,
        }
        
        try:
            response = requests.post(
                self.endpoint_url,
                json=payload,
                timeout=5
            )
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error(f'Failed to send log to remote storage: {e}')
            return False
```

## Configuration

### Environment Variables

Add to `.env`:

```bash
# Log Integrity
INTEGRITY_CHECK_INTERVAL=3600  # Check every hour (seconds)
INTEGRITY_ALERT_WEBHOOK=https://hooks.slack.com/services/...
REMOTE_LOG_ENDPOINT=https://logs.example.com/api/logs
REMOTE_LOG_SECRET=your_hmac_secret_here
```

### Settings Integration

Add to `config/settings/base.py`:

```python
# Log Integrity
LOG_INTEGRITY_CHECK_INTERVAL = config('LOG_INTEGRITY_CHECK_INTERVAL', default=3600)
INTEGRITY_ALERT_WEBHOOK = config('INTEGRITY_ALERT_WEBHOOK', default=None)
```

## Monitoring

### Dashboard Metrics

Track:
- Integrity check success/failure rate
- Number of violations detected
- Time since last successful check
- Log file growth rate

### Alerts

Configure alerts for:
- Integrity check failures
- Multiple violations in short time
- Integrity check not running (heartbeat)

## Testing

### Test Integrity Detection

```python
from django.test import TestCase
from config.log_integrity import LogIntegrityChecker
from pathlib import Path
import tempfile

class LogIntegrityTestCase(TestCase):
    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())
        self.checker = LogIntegrityChecker(self.temp_dir)
    
    def test_integrity_detection(self):
        """Test that file modifications are detected"""
        # Create baseline
        log_file = self.temp_dir / 'test.log'
        log_file.write_text('initial content')
        self.checker.create_baseline()
        
        # Modify file
        log_file.write_text('modified content')
        
        # Verify integrity
        is_valid, violations = self.checker.verify_integrity()
        
        self.assertFalse(is_valid)
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0]['type'], 'modified')
    
    def test_new_file_detection(self):
        """Test that new files are detected"""
        self.checker.create_baseline()
        
        # Create new file
        (self.temp_dir / 'new.log').write_text('new content')
        
        is_valid, violations = self.checker.verify_integrity()
        
        self.assertFalse(is_valid)
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0]['type'], 'new_file')
```

## Incident Response

### If Integrity Violation Detected

1. **Immediate Actions**:
   - Preserve current log files
   - Take snapshot of integrity data
   - Notify security team
   - Do not modify logs further

2. **Investigation**:
   - Compare with backup logs
   - Identify time window of tampering
   - Correlate with other security events
   - Determine attack vector

3. **Recovery**:
   - Restore logs from backup if available
   - Identify attacker's actions
   - Patch security vulnerability
   - Create new integrity baseline

## Compliance

This implementation aligns with:
- **NIST SP 800-92**: Guide to Computer Security Log Management
- **PCI DSS Requirement 10.5.5**: Secure audit trails
- **ISO 27001 A.12.3.1**: Backup of log information
- **GDPR Article 30**: Records of processing activities

## References

- [NIST SP 800-92](https://csrc.nist.gov/publications/detail/sp/800-92/final)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [PCI DSS Requirement 10](https://www.pcisecuritystandards.org/documents/PCI_DSS_v3-2-1.pdf)
