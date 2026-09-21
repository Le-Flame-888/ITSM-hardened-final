"""
Asset Query Handler
Handler for asset queries following CQRS pattern.
"""

from typing import Dict, Any, List
from core.application.queries.base_query import QueryHandler, BaseQuery
from core.domain.exceptions import ValidationException
from assets.application.queries.get_asset_details_query import GetAssetDetailsQuery
from assets.application.queries.search_assets_query import SearchAssetsQuery
from assets.domain.repositories.asset_repository import AssetRepository
from events.domain.services.event_service import EventService


class AssetQueryHandler(QueryHandler[Dict[str, Any]]):
    """
    Handler for asset queries.
    Executes queries and returns results.
    """
    
    def __init__(
        self,
        asset_repository: AssetRepository,
        event_service: EventService
    ):
        self.asset_repository = asset_repository
        self.event_service = event_service
    
    def handle(self, query: BaseQuery) -> Dict[str, Any]:
        """Handle the query and return a result."""
        if isinstance(query, GetAssetDetailsQuery):
            return self._handle_get_asset_details(query)
        elif isinstance(query, SearchAssetsQuery):
            return self._handle_search_assets(query)
        else:
            raise ValidationException(f"Unknown query type: {type(query)}")
    
    def can_handle(self, query: BaseQuery) -> bool:
        """Check if this handler can handle the given query."""
        return isinstance(query, (GetAssetDetailsQuery, SearchAssetsQuery))
    
    def _handle_get_asset_details(self, query: GetAssetDetailsQuery) -> Dict[str, Any]:
        """Handle get asset details query."""
        query.validate()
        
        asset = self.asset_repository.find_by_id(query.asset_id)
        if not asset:
            raise ValidationException(f"Asset not found: {query.asset_id}")
        
        result = asset.to_dict()
        
        if query.include_timeline:
            events = self.event_service.get_asset_events(query.asset_id)
            result['timeline'] = [event.to_dict() for event in events]
        
        return result
    
    def _handle_search_assets(self, query: SearchAssetsQuery) -> Dict[str, Any]:
        """Handle search assets query."""
        query.validate()
        
        # Build filters based on query parameters
        filters = {}
        if query.search_term:
            filters['search_term'] = query.search_term
        if query.asset_type:
            filters['asset_type'] = query.asset_type
        if query.status:
            filters['status'] = query.status
        if query.category_id:
            filters['category_id'] = query.category_id
        if query.direction_id:
            filters['direction_id'] = query.direction_id
        if query.service_id:
            filters['service_id'] = query.service_id
        if query.location_id:
            filters['location_id'] = query.location_id
        if query.assigned_to_id:
            filters['assigned_to_id'] = query.assigned_to_id
        if query.date_from:
            filters['date_from'] = query.date_from
        if query.date_to:
            filters['date_to'] = query.date_to
        
        # Execute search (placeholder - actual implementation would use repository)
        assets = self.asset_repository.find_all()
        
        # Apply pagination
        total = len(assets)
        start = (query.page - 1) * query.page_size
        end = start + query.page_size
        paginated_assets = assets[start:end]
        
        return {
            'assets': [asset.to_dict() for asset in paginated_assets],
            'total': total,
            'page': query.page,
            'page_size': query.page_size,
            'total_pages': (total + query.page_size - 1) // query.page_size
        }
