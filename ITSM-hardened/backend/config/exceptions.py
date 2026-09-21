"""
SIGAI — Custom Exception Handler
Standardized JSON error format for all API responses (OWASP A03).
"""

import logging
from datetime import datetime, timezone

from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError
from django.http import Http404

logger = logging.getLogger('sigai.error')


def custom_exception_handler(exc, context):
    """
    Returns standardized error responses:
    {
        "status": 400,
        "code": "VALIDATION_ERROR",
        "message": "Human-readable message",
        "errors": {...},
        "timestamp": "ISO 8601",
        "path": "/api/v1/..."
    }
    """
    response = exception_handler(exc, context)

    if response is not None:
        request = context.get('request')
        path = request.path if request else ''

        # Determine error code
        if isinstance(exc, ValidationError):
            code = 'VALIDATION_ERROR'
            message = 'Les données fournies sont invalides.'
            errors = response.data
        elif isinstance(exc, Http404):
            code = 'NOT_FOUND'
            message = 'La ressource demandée est introuvable.'
            errors = None
        else:
            code = getattr(exc, 'default_code', 'ERROR').upper()
            message = str(exc.detail) if hasattr(exc, 'detail') else str(exc)
            errors = response.data if isinstance(response.data, dict) else None

        response.data = {
            'status': response.status_code,
            'code': code,
            'message': message,
            'errors': errors,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'path': path,
        }

        # Log server errors
        if response.status_code >= 500:
            logger.error(
                f"Server error {response.status_code} at {path}: {message}",
                exc_info=True
            )

    return response
