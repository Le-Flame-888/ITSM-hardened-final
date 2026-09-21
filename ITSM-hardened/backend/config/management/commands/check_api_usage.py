from django.core.management.base import BaseCommand
from monitoring.api_usage import APIKeyMonitor


class Command(BaseCommand):
    help = 'Check API key usage for anomalies and high usage patterns'

    def handle(self, *args, **options):
        self.stdout.write('Checking API key usage for anomalies...')
        
        # List of services to monitor (add more as needed)
        services = ['email', 'sms', 'sentry', 'datadog']
        
        for service in services:
            monitor = APIKeyMonitor(service)
            stats = monitor.get_usage_stats()
            
            if not stats:
                self.stdout.write(self.style.NOTICE(f'No usage data for {service}'))
                continue
            
            total_requests = stats.get('total_requests', 0)
            failed_requests = stats.get('failed_requests', 0)
            
            # Check for high usage
            if total_requests > 1000:
                self.stdout.write(
                    self.style.WARNING(
                        f'High usage for {service}: {total_requests} requests/hour'
                    )
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Normal usage for {service}: {total_requests} requests/hour'
                    )
                )
            
            # Check for high failure rate
            if failed_requests > 100:
                self.stdout.write(
                    self.style.ERROR(
                        f'High failure rate for {service}: {failed_requests} failures'
                    )
                )
            elif failed_requests > 0:
                self.stdout.write(
                    self.style.WARNING(
                        f'Failures detected for {service}: {failed_requests} failures'
                    )
                )
            
            # Show endpoint breakdown if available
            endpoints = stats.get('endpoints', {})
            if endpoints:
                self.stdout.write(f'  Endpoint usage for {service}:')
                for endpoint, count in endpoints.items():
                    self.stdout.write(f'    - {endpoint}: {count} requests')
        
        self.stdout.write(self.style.SUCCESS('API key usage check completed'))
