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
