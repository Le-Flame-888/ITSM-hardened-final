"""
List Users Query
Query for retrieving multiple users with filters.
"""

import uuid
from typing import Optional, List
from core.application.queries.base_query import BaseQuery
from core.domain.exceptions import ValidationException


class ListUsersQuery(BaseQuery):
    """
    Query for retrieving multiple users with optional filters.
    """
    
    def __init__(
        self,
        role: Optional[str] = None,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None,
        is_active: Optional[bool] = None,
        mfa_enabled: Optional[bool] = None
    ):
        super().__init__()
        self.role = role
        self.ministry_id = ministry_id
        self.direction_id = direction_id
        self.service_id = service_id
        self.office_id = office_id
        self.is_active = is_active
        self.mfa_enabled = mfa_enabled
    
    def validate(self) -> None:
        """Validate the list users query."""
        # No required fields, all are optional filters
        pass
