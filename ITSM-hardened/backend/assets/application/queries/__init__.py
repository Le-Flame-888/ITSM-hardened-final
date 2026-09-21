"""
Asset Queries
Query objects for asset-related operations following CQRS pattern.
"""

from .get_asset_details_query import GetAssetDetailsQuery
from .search_assets_query import SearchAssetsQuery

__all__ = [
    'GetAssetDetailsQuery',
    'SearchAssetsQuery',
]
