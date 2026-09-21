import logging
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger('sigai.audit')


class APIKeyMonitor:
    """
    Monitor API key usage for external services
    Tracks request counts, failure rates, and endpoint usage
    """
    
    def __init__(self, service_name):
        self.service_name = service_name
        self.cache_key = f'api_usage_{service_name}'
    
    def track_usage(self, endpoint, status_code):
        """
        Track API key usage for monitoring
        
        Args:
            endpoint: The API endpoint called
            status_code: HTTP status code of the response
        """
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
        
        # Log if failure rate is high (>10%)
        if usage_data['total_requests'] > 0:
            failure_rate = usage_data['failed_requests'] / usage_data['total_requests']
            if failure_rate > 0.1:
                logger.warning(
                    f'High failure rate for {self.service_name}: '
                    f'{usage_data["failed_requests"]}/{usage_data["total_requests"]} '
                    f'({failure_rate:.1%})'
                )
    
    def get_usage_stats(self):
        """
        Get current usage statistics
        
        Returns:
            dict: Usage statistics including total requests, failures, and endpoint breakdown
        """
        return cache.get(self.cache_key, {})
    
    def reset_stats(self):
        """
        Reset usage statistics
        """
        cache.delete(self.cache_key)
        logger.info(f'Reset usage statistics for {self.service_name}')
