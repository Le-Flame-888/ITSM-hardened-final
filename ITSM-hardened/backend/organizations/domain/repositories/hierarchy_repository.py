"""
Hierarchy Repository Interface
Defines the contract for hierarchy traversal operations.
"""

import uuid
from typing import List, Dict, Optional
from organizations.domain.entities.ministry import Ministry
from organizations.domain.entities.direction import Direction
from organizations.domain.entities.service import Service
from organizations.domain.entities.office import Office
from organizations.domain.entities.location import Location


class HierarchyRepository:
    """
    Repository interface for organization hierarchy operations.
    Provides methods to traverse and query the organizational hierarchy.
    """
    
    def get_full_hierarchy(self, ministry_id: uuid.UUID) -> Dict:
        """
        Get the complete hierarchy for a ministry.
        Returns a nested structure with all directions, services, offices, and locations.
        """
        pass
    
    def get_user_hierarchy_path(self, user_id: uuid.UUID) -> List[Dict]:
        """
        Get the organizational path for a user.
        Returns the path from ministry to location for a user.
        """
        pass
    
    def get_all_users_in_hierarchy(
        self,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None,
        location_id: Optional[uuid.UUID] = None
    ) -> List[uuid.UUID]:
        """
        Get all user IDs in a specific level of the hierarchy.
        If location_id is provided, returns users in that location.
        If office_id is provided, returns users in that office and all its locations.
        And so on up the hierarchy.
        """
        pass
    
    def get_asset_count_by_hierarchy(
        self,
        ministry_id: Optional[uuid.UUID] = None,
        direction_id: Optional[uuid.UUID] = None,
        service_id: Optional[uuid.UUID] = None,
        office_id: Optional[uuid.UUID] = None,
        location_id: Optional[uuid.UUID] = None
    ) -> int:
        """
        Get the count of assets in a specific level of the hierarchy.
        """
        pass
    
    def get_hierarchy_statistics(self, ministry_id: uuid.UUID) -> Dict:
        """
        Get statistics for a ministry's hierarchy.
        Includes counts of directions, services, offices, locations, users, and assets.
        """
        pass
