"""
Get Permissions Query
Query for retrieving user permissions.
"""

import uuid
from core.application.queries.base_query import BaseQuery
from core.domain.exceptions import ValidationException


class GetPermissionsQuery(BaseQuery):
    """
    Query for retrieving permissions for a user.
    """
    
    def __init__(self, user_id: uuid.UUID):
        super().__init__()
        self.user_id = user_id
    
    def validate(self) -> None:
        """Validate the get permissions query."""
        if not self.user_id:
            raise ValidationException("User ID is required", field='user_id')
