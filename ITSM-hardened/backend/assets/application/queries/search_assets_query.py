"""
Search Assets Query
Query for searching and filtering assets.
"""

from typing import Optional, List
import uuid
from datetime import datetime
from core.application.queries.base_query import BaseQuery
from core.domain.exceptions import ValidationException


class SearchAssetsQuery(BaseQuery):
    """
    Query for searching and filtering assets.
    """
    
    def __init__(
        self,
        search_term: Optional[str] = None,
        asset_type: Optional[str] = None,
        status: Optional[str] = None,
        category_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        location_id: Optional[uuid.UUID] = None,
        assigned_to_id: Optional[uuid.UUID] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = 'created_at',
        sort_order: str = 'desc'
    ):
        super().__init__()
        
        self.search_term = search_term
        self.asset_type = asset_type
        self.status = status
        self.category_id = category_id
        self.direction_id = direction_id
        self.service_id = service_id
        self.location_id = location_id
        self.assigned_to_id = assigned_to_id
        self.date_from = date_from
        self.date_to = date_to
        self.page = page
        self.page_size = page_size
        self.sort_by = sort_by
        self.sort_order = sort_order
    
    def validate(self) -> None:
        """Validate the query."""
        if self.page < 1:
            raise ValidationException("Page must be at least 1", field='page')
        
        if self.page_size < 1 or self.page_size > 100:
            raise ValidationException("Page size must be between 1 and 100", field='page_size')
        
        if self.sort_order not in ['asc', 'desc']:
            raise ValidationException("Sort order must be 'asc' or 'desc'", field='sort_order')
        
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValidationException("Date from must be before date to", field='date_from')
