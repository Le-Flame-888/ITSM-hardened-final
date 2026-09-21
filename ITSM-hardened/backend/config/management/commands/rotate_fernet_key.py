from django.core.management.base import BaseCommand
from cryptography.fernet import Fernet
from decouple import config
from assets.models import Actif
import logging

logger = logging.getLogger('sigai.audit')


class Command(BaseCommand):
    help = 'Rotate Fernet encryption key and re-encrypt sensitive data'

    def handle(self, *args, **options):
        self.stdout.write('Starting Fernet key rotation...')
        
        # Generate new key
        new_key = Fernet.generate_key()
        new_fernet = Fernet(new_key)
        
        # Get old key
        try:
            old_key = config('FERNET_KEY').encode()
            old_fernet = Fernet(old_key)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Failed to load FERNET_KEY: {e}'))
            return
        
        # Re-encrypt sensitive fields
        reencrypted_count = 0
        failed_count = 0
        
        for actif in Actif.objects.all():
            if actif.cle_licence:
                try:
                    decrypted = old_fernet.decrypt(actif.cle_licence.encode())
                    actif.cle_licence = new_fernet.encrypt(decrypted).decode()
                    actif.save()
                    reencrypted_count += 1
                except Exception as e:
                    failed_count += 1
                    self.stdout.write(self.style.ERROR(f'Failed to re-encrypt actif {actif.id}: {e}'))
                    logger.error(f'Failed to re-encrypt actif {actif.id}: {e}')
        
        self.stdout.write(self.style.SUCCESS(f'Successfully re-encrypted {reencrypted_count} license keys'))
        if failed_count > 0:
            self.stdout.write(self.style.WARNING(f'Failed to re-encrypt {failed_count} license keys'))
        
        self.stdout.write(self.style.SUCCESS(f'New Fernet key: {new_key.decode()}'))
        self.stdout.write(self.style.WARNING('Update FERNET_KEY in environment variables and restart application'))
        
        logger.info(f'Fernet key rotation completed. Re-encrypted: {reencrypted_count}, Failed: {failed_count}')
