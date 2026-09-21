"""
SIGAI — Security Utilities
Input validation and sanitization functions (OWASP A03)
"""

import re
import html
from typing import Any, Optional


def get_client_ip(request) -> str:
    """
    Safely resolve the client IP address for security-sensitive decisions
    (rate limiting, brute-force lockout, audit logging).

    X-Forwarded-For is attacker-controlled unless it is stripped/overwritten
    by a trusted reverse proxy. We therefore only trust it up to
    settings.TRUSTED_PROXY_COUNT hops (0 by default = never trust it, always
    use the socket-level REMOTE_ADDR). Operators that terminate TLS behind a
    reverse proxy must set TRUSTED_PROXY_COUNT to the number of trusted
    proxies in front of Django, and that proxy must overwrite (not append to)
    X-Forwarded-For for incoming client requests.
    """
    from django.conf import settings

    remote_addr = request.META.get('REMOTE_ADDR', 'unknown')
    trusted_proxy_count = getattr(settings, 'TRUSTED_PROXY_COUNT', 0)

    if trusted_proxy_count <= 0:
        return remote_addr

    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if not x_forwarded_for:
        return remote_addr

    hops = [hop.strip() for hop in x_forwarded_for.split(',') if hop.strip()]
    if len(hops) < trusted_proxy_count:
        # Fewer hops than trusted proxies configured — don't trust a value
        # that could have been forged by the client.
        return remote_addr

    # The client's real IP is the one furthest from the app server, but only
    # the last `trusted_proxy_count` hops were actually appended by proxies
    # we trust; anything before that is client-supplied and unverifiable.
    return hops[-trusted_proxy_count]


def sanitize_string(input_string: str, max_length: Optional[int] = None) -> str:
    """
    Sanitize string input to prevent XSS attacks.
    
    Args:
        input_string: The string to sanitize
        max_length: Maximum allowed length (None for no limit)
    
    Returns:
        Sanitized string
    """
    if not input_string:
        return ""
    
    # Convert to string if not already
    if not isinstance(input_string, str):
        input_string = str(input_string)
    
    # Trim whitespace
    sanitized = input_string.strip()
    
    # Escape HTML entities
    sanitized = html.escape(sanitized)
    
    # Remove potentially dangerous patterns
    sanitized = re.sub(r'javascript:', '', sanitized, flags=re.IGNORECASE)
    sanitized = re.sub(r'on\w+\s*=', '', sanitized, flags=re.IGNORECASE)
    
    # Apply max length if specified
    if max_length and len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized


def validate_email(email: str) -> bool:
    """
    Validate email format.
    
    Args:
        email: Email address to validate
    
    Returns:
        True if valid, False otherwise
    """
    if not email:
        return False
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_pattern, email) is not None


def validate_uuid(uuid_string: str) -> bool:
    """
    Validate UUID format.
    
    Args:
        uuid_string: UUID string to validate
    
    Returns:
        True if valid, False otherwise
    """
    if not uuid_string:
        return False
    
    uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    return re.match(uuid_pattern, uuid_string.lower()) is not None


def sanitize_dict(data: dict, max_string_length: int = 1000) -> dict:
    """
    Sanitize all string values in a dictionary.
    
    Args:
        data: Dictionary to sanitize
        max_string_length: Maximum length for string values
    
    Returns:
        Sanitized dictionary
    """
    sanitized = {}
    for key, value in data.items():
        if isinstance(value, str):
            sanitized[key] = sanitize_string(value, max_string_length)
        elif isinstance(value, dict):
            sanitized[key] = sanitize_dict(value, max_string_length)
        elif isinstance(value, list):
            sanitized[key] = [sanitize_dict(item, max_string_length) if isinstance(item, dict) else sanitize_string(item, max_string_length) if isinstance(item, str) else item for item in value]
        else:
            sanitized[key] = value
    return sanitized


def validate_sql_injection(input_string: str) -> bool:
    """
    Check for potential SQL injection patterns.
    
    Args:
        input_string: String to check
    
    Returns:
        True if injection pattern detected, False otherwise
    """
    if not input_string:
        return False
    
    dangerous_patterns = [
        r"(\bOR\b|\bAND\b)\s+\d+\s*=\s*\d+",
        r"(\bOR\b|\bAND\b)\s+['\"]",
        r";\s*(DROP|DELETE|INSERT|UPDATE|ALTER|CREATE|EXEC)",
        r"UNION\s+SELECT",
        r"--",
        r"/\*.*\*/",
        r"xp_cmdshell",
        r"sp_executesql",
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, input_string, re.IGNORECASE):
            return True
    
    return False


def validate_path_traversal(input_string: str) -> bool:
    """
    Check for potential path traversal patterns.
    
    Args:
        input_string: String to check
    
    Returns:
        True if path traversal pattern detected, False otherwise
    """
    if not input_string:
        return False
    
    dangerous_patterns = [
        r'\.\./',
        r'\.\.\\',
        r'%2e%2e%2f',
        r'%2e%2e%5c',
        r'~/',
        r'~\\',
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, input_string, re.IGNORECASE):
            return True
    
    return False


def safe_cast_int(value: Any, default: int = 0) -> int:
    """
    Safely cast a value to integer.
    
    Args:
        value: Value to cast
        default: Default value if casting fails
    
    Returns:
        Integer value or default
    """
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_cast_float(value: Any, default: float = 0.0) -> float:
    """
    Safely cast a value to float.
    
    Args:
        value: Value to cast
        default: Default value if casting fails
    
    Returns:
        Float value or default
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        return default
