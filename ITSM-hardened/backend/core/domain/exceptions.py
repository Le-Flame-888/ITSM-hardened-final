"""
Domain Exception Classes
Provides custom exception classes for domain-specific errors.
"""

from typing import Optional


class DomainException(Exception):
    """Base exception for all domain-related errors."""
    
    def __init__(self, message: str, details: Optional[dict] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)
    
    def to_dict(self) -> dict:
        """Convert exception to dictionary representation."""
        return {
            'error_type': self.__class__.__name__,
            'message': self.message,
            'details': self.details,
        }


class ValidationException(DomainException):
    """Exception raised when domain validation fails."""
    
    def __init__(self, message: str, field: Optional[str] = None, details: Optional[dict] = None):
        self.field = field
        full_details = details or {}
        if field:
            full_details['field'] = field
        super().__init__(message, full_details)


class NotFoundException(DomainException):
    """Exception raised when a requested entity is not found."""
    
    def __init__(self, entity_type: str, entity_id: str):
        message = f"{entity_type} with ID '{entity_id}' not found"
        details = {
            'entity_type': entity_type,
            'entity_id': entity_id,
        }
        super().__init__(message, details)


class BusinessRuleException(DomainException):
    """Exception raised when a business rule is violated."""
    
    def __init__(self, message: str, rule_name: Optional[str] = None, details: Optional[dict] = None):
        self.rule_name = rule_name
        full_details = details or {}
        if rule_name:
            full_details['rule_name'] = rule_name
        super().__init__(message, full_details)


class ConcurrencyException(DomainException):
    """Exception raised when a concurrency conflict is detected."""
    
    def __init__(self, message: str = "Concurrency conflict detected", details: Optional[dict] = None):
        super().__init__(message, details)


class AuthorizationException(DomainException):
    """Exception raised when authorization fails."""
    
    def __init__(self, message: str = "Authorization failed", required_permission: Optional[str] = None):
        details = {}
        if required_permission:
            details['required_permission'] = required_permission
        super().__init__(message, details)
