"""
Get User Query
Query for retrieving a single user.
"""

import uuid
from core.application.queries.base_query import BaseQuery
from core.domain.exceptions import ValidationException


class GetUserQuery(BaseQuery):
    """
    Query for retrieving a single user by ID.
    """
    
    def __init__(self, user_id: uuid.UUID):
        super().__init__()
        self.user_id = user_id
    
    def validate(self) -> None:
        """Validate the get user query."""
        if not self.user_id:
            raise ValidationException("User ID is required", field='user_id')
