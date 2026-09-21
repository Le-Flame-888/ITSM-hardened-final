from django.core.management.base import BaseCommand
from authentication.models import CustomUser


class Command(BaseCommand):
    help = 'Migrate existing user roles to new role names'

    def handle(self, *args, **options):
        role_mapping = {
            'admin_dsi': 'super_admin',
            'chef_service': 'service_manager',
            'agent': 'it_operator',
            'auditeur': 'auditor',
        }

        updated_count = 0
        for old_role, new_role in role_mapping.items():
            users = CustomUser.objects.filter(role=old_role)
            count = users.update(role=new_role)
            updated_count += count
            self.stdout.write(f'Migrated {count} users from {old_role} to {new_role}')

        self.stdout.write(
            self.style.SUCCESS(f'Successfully migrated {updated_count} users to new role names')
        )
