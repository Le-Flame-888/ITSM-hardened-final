from django.core.cache import cache
from django.http import HttpResponse
from django.conf import settings
import logging

from config.utils import get_client_ip

logger = logging.getLogger('sigai.audit')


class DDoSMiddleware:
    """
    DDoS Protection Middleware
    Implements rate limiting and IP blocking to mitigate DDoS attacks
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        # Configuration thresholds
        self.request_threshold = getattr(settings, 'DDOS_REQUEST_THRESHOLD', 1000)
        self.block_duration = getattr(settings, 'DDOS_BLOCK_DURATION', 3600)  # 1 hour
        self.window_duration = getattr(settings, 'DDOS_WINDOW_DURATION', 60)  # 1 minute
    
    def __call__(self, request):
        # Skip OPTIONS requests (CORS preflight)
        if request.method == 'OPTIONS':
            return self.get_response(request)
        
        ip = get_client_ip(request)
        
        # Check if IP is blocked
        if cache.get(f'blocked_{ip}'):
            logger.warning(f'Blocked IP attempted access: {ip}')
            # No CORS headers are set here: django-cors-headers (which sits
            # earlier in MIDDLEWARE) still runs on the way out and will apply
            # the real, origin-checked CORS headers. Hardcoding
            # Access-Control-Allow-Origin: * here previously produced a
            # second, wildcard ACAO header on top of the strict one added by
            # corsheaders, which is both invalid (duplicate header) and an
            # unintended bypass of the CORS_ALLOWED_ORIGINS allowlist.
            return HttpResponse('Too many requests', status=429)
        
        # Track request count
        cache_key = f'requests_{ip}'
        requests = cache.get(cache_key, 0)
        
        if requests > self.request_threshold:
            # Block IP for configured duration
            cache.set(f'blocked_{ip}', True, self.block_duration)
            logger.warning(f'IP blocked due to excessive requests: {ip} ({requests} requests)')
            return HttpResponse('Too many requests', status=429)
        
        # Increment counter
        cache.set(cache_key, requests + 1, self.window_duration)
        
        response = self.get_response(request)
        
        # Add rate limit headers
        response['X-RateLimit-Limit'] = str(self.request_threshold)
        response['X-RateLimit-Remaining'] = str(self.request_threshold - requests - 1)
        
        return response
