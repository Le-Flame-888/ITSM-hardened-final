"""
Django Hierarchy Repository Implementation
Django ORM implementation of HierarchyRepository interface.
"""

import uuid
from typing import List, Dict, Optional
from organizations.domain.repositories.hierarchy_repository import HierarchyRepository
from organizations.infrastructure.models import (
    DjangoMinistry, DjangoDirection, DjangoService,
    DjangoOffice, DjangoLocation
)
from identity.infrastructure.models import DjangoUser


class DjangoHierarchyRepository(HierarchyRepository):
    """
    Django ORM implementation of HierarchyRepository.
    Provides hierarchy traversal operations using Django ORM.
    """
    
    def get_full_hierarchy(self, ministry_id: uuid.UUID) -> Dict:
        """
        Get the complete hierarchy for a ministry.
        Returns a nested structure with all directions, services, offices, and locations.
        """
        try:
            ministry = DjangoMinistry.objects.get(id=ministry_id)
        except DjangoMinistry.DoesNotExist:
            return {}
        
        hierarchy = {
            'ministry': {
                'id': str(ministry.id),
                'nom': ministry.nom,
                'code': ministry.code,
            },
            'directions': []
        }
        
        directions = DjangoDirection.objects.filter(ministry_id=ministry_id)
        for direction in directions:
            direction_data = {
                'id': str(direction.id),
                'nom': direction.nom,
                'code': direction.code,
                'services': []
            }
            
            services = DjangoService.objects.filter(direction_id=direction.id)
            for service in services:
                service_data = {
                    'id': str(service.id),
                    'nom': service.nom,
                    'code': service.code,
                    'offices': []
                }
                
                offices = DjangoOffice.objects.filter(service_id=service.id)
                for office in offices:
                    office_data = {
                        'id': str(office.id),
                        'nom': office.nom,
                        'code': office.code,
                        'locations': []
                    }
                    
                    locations = DjangoLocation.objects.filter(office_id=office.id)
                    for location in locations:
                        office_data['locations'].append({
                            'id': str(location.id),
                            'nom': location.nom,
                            'description': f"{location.batiment} - {location.etage} - {location.salle}" if location.batiment else location.nom,
                        })
                    
                    service_data['offices'].append(office_data)
                
                direction_data['services'].append(service_data)
            
            hierarchy['directions'].append(direction_data)
        
        return hierarchy
    
    def get_user_hierarchy_path(self, user_id: uuid.UUID) -> List[Dict]:
        """
        Get the organizational path for a user.
        Returns the path from ministry to location for a user.
        """
        try:
            user = DjangoUser.objects.get(id=user_id)
        except DjangoUser.DoesNotExist:
            return []
        
        path = []
        
        if user.ministry_id:
            try:
                ministry = DjangoMinistry.objects.get(id=user.ministry_id)
                path.append({
                    'level': 'ministry',
                    'id': str(ministry.id),
                    'nom': ministry.nom,
                    'code': ministry.code,
                })
            except DjangoMinistry.DoesNotExist:
                pass
        
        if user.direction_id:
            try:
                direction = DjangoDirection.objects.get(id=user.direction_id)
                path.append({
                    'level': 'direction',
                    'id': str(direction.id),
                    'nom': direction.nom,
                    'code': direction.code,
                })
            except DjangoDirection.DoesNotExist:
                pass
        
        if user.service_id:
            try:
                service = DjangoService.objects.get(id=user.service_id)
                path.append({
                    'level': 'service',
                    'id': str(service.id),
                    'nom': service.nom,
                    'code': service.code,
                })
            except DjangoService.DoesNotExist:
                pass
        
        if user.office_id:
            try:
                office = DjangoOffice.objects.get(id=user.office_id)
                path.append({
                    'level': 'office',
                    'id': str(office.id),
                    'nom': office.nom,
                    'code': office.code,
                })
            except DjangoOffice.DoesNotExist:
                pass
        
        if user.location_id:
            try:
                location = DjangoLocation.objects.get(id=user.location_id)
                path.append({
                    'level': 'location',
                    'id': str(location.id),
                    'nom': location.nom,
                    'description': f"{location.batiment} - {location.etage} - {location.salle}" if location.batiment else location.nom,
                })
            except DjangoLocation.DoesNotExist:
                pass
        
        return path
    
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
        """
        from django.db.models import Q
        
        query = Q()
        
        if location_id:
            query &= Q(location_id=location_id)
        elif office_id:
            query &= Q(office_id=office_id)
        elif service_id:
            query &= Q(service_id=service_id)
        elif direction_id:
            query &= Q(direction_id=direction_id)
        elif ministry_id:
            query &= Q(ministry_id=ministry_id)
        
        users = DjangoUser.objects.filter(query)
        return [user.id for user in users]
    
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
        from assets.infrastructure.models import DjangoAsset
        from django.db.models import Q
        
        query = Q()
        
        if location_id:
            query &= Q(location_id=location_id)
        elif office_id:
            query &= Q(office_id=office_id)
        elif service_id:
            query &= Q(service_id=service_id)
        elif direction_id:
            query &= Q(direction_id=direction_id)
        elif ministry_id:
            query &= Q(ministry_id=ministry_id)
        
        return DjangoAsset.objects.filter(query).count()
    
    def get_hierarchy_statistics(self, ministry_id: uuid.UUID) -> Dict:
        """
        Get statistics for a ministry's hierarchy.
        Includes counts of directions, services, offices, locations, users, and assets.
        """
        from assets.infrastructure.models import DjangoAsset
        
        stats = {
            'ministry_id': str(ministry_id),
            'directions_count': DjangoDirection.objects.filter(ministry_id=ministry_id).count(),
            'services_count': 0,
            'offices_count': 0,
            'locations_count': 0,
            'users_count': DjangoUser.objects.filter(ministry_id=ministry_id).count(),
            'assets_count': DjangoAsset.objects.filter(ministry_id=ministry_id).count(),
        }
        
        directions = DjangoDirection.objects.filter(ministry_id=ministry_id)
        for direction in directions:
            services = DjangoService.objects.filter(direction_id=direction.id)
            stats['services_count'] += services.count()
            
            for service in services:
                offices = DjangoOffice.objects.filter(service_id=service.id)
                stats['offices_count'] += offices.count()
                
                for office in offices:
                    locations = DjangoLocation.objects.filter(office_id=office.id)
                    stats['locations_count'] += locations.count()
        
        return stats
