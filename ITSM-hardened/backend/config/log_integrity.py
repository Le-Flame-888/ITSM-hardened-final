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
            return True, []
        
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
