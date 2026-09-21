# DDoS Protection Measures

## Overview
This document outlines DDoS protection measures implemented in SIGAI to mitigate distributed denial-of-service attacks.

## Current Protection Layers

### 1. Application-Level Rate Limiting
**Location**: `config/settings/base.py`

```python
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',      # Anonymous users
        'user': '1000/hour',     # Authenticated users
        'login': '5/m',          # Login endpoint
    },
}
```

**Protection Level**: Basic
- Prevents brute force attacks
- Limits resource consumption per user
- Does not protect against distributed attacks

### 2. Custom Login Rate Limiting
**Location**: `authentication/views.py`

```python
from rest_framework.throttling import AnonRateThrottle

class LoginRateThrottle(AnonRateThrottle):
    rate = '5/m'
    scope = 'login'
```

**Protection Level**: Medium
- Specifically protects authentication endpoints
- Prevents credential stuffing attacks

## Recommended Additional Protection Layers

### 3. Nginx Rate Limiting (Web Server Level)

Add to Nginx configuration:

```nginx
# Rate limiting zones
limit_req_zone $binary_remote_addr zone=login_limit:10m rate=5r/m;
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
limit_req_zone $binary_remote_addr zone=general_limit:10m rate=20r/s;

# Apply to login endpoint
location /api/v1/auth/login/ {
    limit_req zone=login_limit burst=3 nodelay;
    limit_req_status 429;
    # ... other config
}

# Apply to API endpoints
location /api/v1/ {
    limit_req zone=api_limit burst=10 nodelay;
    limit_req_status 429;
    # ... other config
}

# General limit
location / {
    limit_req zone=general_limit burst=20 nodelay;
    limit_req_status 429;
    # ... other config
}
```

### 4. Fail2Ban Integration

Create `/etc/fail2ban/jail.local`:

```ini
[sigai-auth]
enabled = true
port = http,https
filter = sigai-auth
logpath = /var/log/nginx/access.log
maxretry = 5
findtime = 600
bantime = 3600

[sigai-api-abuse]
enabled = true
port = http,https
filter = sigai-api-abuse
logpath = /var/log/nginx/access.log
maxretry = 100
findtime = 60
bantime = 1800
```

Create `/etc/fail2ban/filter.d/sigai-auth.conf`:

```ini
[Definition]
failregex = ^<HOST> .*POST /api/v1/auth/login/.* 429
ignoreregex =
```

### 5. Cloudflare DDoS Protection (Recommended for Production)

**Setup**:
1. Point domain to Cloudflare
2. Enable "Under Attack Mode" during attacks
3. Configure rate limiting rules:
   - 100 requests/minute per IP
   - Challenge suspicious traffic
   - Block known bad IPs

**Cloudflare WAF Rules**:
```yaml
# Block SQL injection attempts
(http.request.uri contains "UNION") or 
(http.request.uri contains "SELECT") or
(http.request.uri contains "DROP")

# Block XSS attempts
(http.request.uri contains "<script") or
(http.request.uri contains "javascript:")

# Rate limiting
(http.request.uri.path matches "^/api/v1/") and 
(rate_limit > 100)
```

### 6. Django Middleware for Advanced Protection

Create `backend/config/ddos_middleware.py`:

```python
from django.core.cache import cache
from django.http import HttpResponse
import time

class DDoSMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip = self.get_client_ip(request)
        
        # Check if IP is blocked
        if cache.get(f'blocked_{ip}'):
            return HttpResponse('Too many requests', status=429)
        
        # Track request count
        cache_key = f'requests_{ip}'
        requests = cache.get(cache_key, 0)
        
        if requests > 1000:  # Threshold
            # Block IP for 1 hour
            cache.set(f'blocked_{ip}', True, 3600)
            return HttpResponse('Too many requests', status=429)
        
        # Increment counter
        cache.set(cache_key, requests + 1, 60)
        
        response = self.get_response(request)
        return response
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
```

Add to `MIDDLEWARE` in settings:
```python
'config.ddos_middleware.DDoSMiddleware',
```

## Monitoring and Detection

### 1. Traffic Monitoring

Create monitoring script `monitor_traffic.py`:

```python
import psutil
import time
from datetime import datetime

def monitor_traffic():
    while True:
        # Network I/O
        net_io = psutil.net_io_counters()
        
        # Active connections
        connections = len(psutil.net_connections())
        
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # Memory usage
        memory_percent = psutil.virtual_memory().percent
        
        # Log metrics
        print(f"[{datetime.now()}] Connections: {connections}, CPU: {cpu_percent}%, Memory: {memory_percent}%")
        
        # Alert if thresholds exceeded
        if connections > 1000:
            print("ALERT: High connection count")
        
        if cpu_percent > 80:
            print("ALERT: High CPU usage")
        
        time.sleep(60)
```

### 2. Log Analysis

Use `fail2ban-client` to check status:
```bash
fail2ban-client status sigai-auth
fail2ban-client status sigai-api-abuse
```

### 3. Real-time Alerts

Set up alerts for:
- Sudden traffic spikes (>10x normal)
- High error rates (>5%)
- Blocked IP count increase
- Server resource exhaustion

## Response Procedures

### Level 1: Minor Attack (Traffic < 2x normal)
1. Enable Cloudflare "Under Attack Mode"
2. Increase rate limiting thresholds
3. Monitor logs for attack patterns
4. Notify security team

### Level 2: Moderate Attack (Traffic 2-10x normal)
1. Enable all rate limiting
2. Block suspicious IP ranges
3. Enable CAPTCHA on login
4. Scale up resources if needed
5. Notify stakeholders

### Level 3: Severe Attack (Traffic > 10x normal)
1. Enable full DDoS protection mode
2. Block all non-essential endpoints
3. Enable maintenance mode
4. Engage DDoS mitigation service
5. Incident response team activation

## Testing

### Load Testing
Use tools like `locust` or `k6` to test rate limiting:

```python
# locustfile.py
from locust import HttpUser, task, between

class SIGAIUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def login(self):
        self.client.post("/api/v1/auth/login/", json={
            "email": "test@example.com",
            "password": "test123"
        })
```

Run test:
```bash
locust -f locustfile.py --host=https://api.example.com --users 100 --spawn-rate 10
```

## Configuration Checklist

- [ ] Application-level rate limiting configured
- [ ] Nginx rate limiting configured
- [ ] Fail2Ban installed and configured
- [ ] Cloudflare DDoS protection enabled
- [ ] DDoS middleware implemented
- [ ] Traffic monitoring setup
- [ ] Alert system configured
- [ ] Response procedures documented
- [ ] Load testing completed
- [ ] Team trained on response procedures

## References

- [OWASP DDoS Protection Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html)
- [Nginx Rate Limiting](https://docs.nginx.com/nginx/admin-guide/security-controls/limiting-requests/)
- [Cloudflare DDoS Protection](https://www.cloudflare.com/ddos/)
