"""
Get Asset Details Query
Query for retrieving detailed information about a specific asset.
"""

from typing import Optional
import uuid
from core.application.queries.base_query import BaseQuery
from core.domain.exceptions import ValidationException


class GetAssetDetailsQuery(BaseQuery):
    """
    Query for retrieving detailed information about a specific asset.
    """
    
    def __init__(self, asset_id: uuid.UUID, include_timeline: bool = False):
        super().__init__()
        
        self.asset_id = asset_id
        self.include_timeline = include_timeline
    
    def validate(self) -> None:
        """Validate the query."""
        if not self.asset_id:
            raise ValidationException("Asset ID is required", field='asset_id')
