"""
Common Type Definitions
Provides type aliases and common types used across the domain.
"""

from typing import NewType
import uuid
from datetime import datetime

# Type aliases for better type safety and documentation
UUID = NewType('UUID', uuid.UUID)
DateTime = NewType('DateTime', datetime)

# Common type hints
from typing import Dict, List, Optional, Any, Callable, TypeVar, Generic

T = TypeVar('T')
