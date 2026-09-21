from django.core.management.base import BaseCommand
from authentication.models import CustomUser


class Command(BaseCommand):
    help = 'Set a user as super_admin for testing purposes'

    def add_arguments(self, parser):
        parser.add_argument('email', type=str, help='User email to set as super_admin')

    def handle(self, *args, **options):
        email = options['email']
        try:
            user = CustomUser.objects.get(email=email)
            user.role = 'super_admin'
            user.save()
            self.stdout.write(
                self.style.SUCCESS(f'Successfully set {email} as super_admin')
            )
        except CustomUser.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'User with email {email} does not exist')
            )
