"""
Dashboard Statistics Service
Domain service for computing dashboard statistics using event-driven data.
"""

from typing import Dict, Any, List
from datetime import datetime, timedelta
from events.domain.services.event_service import EventService
from assets.domain.repositories.asset_repository import AssetRepository
from assignments.domain.repositories.assignment_repository import AssignmentRepository
from maintenance.domain.repositories.maintenance_ticket_repository import MaintenanceTicketRepository
from licenses.domain.repositories.software_license_repository import SoftwareLicenseRepository
from procurement.domain.repositories.contract_repository import ContractRepository
from procurement.domain.repositories.purchase_order_repository import PurchaseOrderRepository
from events.domain.value_objects.event_type import EventType
from events.domain.value_objects.event_severity import EventSeverity


class DashboardStatisticsService:
    """
    Domain service for computing dashboard statistics.
    Uses event-driven architecture to provide real-time statistics.
    """
    
    def __init__(
        self,
        event_service: EventService,
        asset_repository: AssetRepository,
        assignment_repository: AssignmentRepository,
        maintenance_repository: MaintenanceTicketRepository,
        license_repository: SoftwareLicenseRepository,
        contract_repository: ContractRepository,
        po_repository: PurchaseOrderRepository
    ):
        self.event_service = event_service
        self.asset_repository = asset_repository
        self.assignment_repository = assignment_repository
        self.maintenance_repository = maintenance_repository
        self.license_repository = license_repository
        self.contract_repository = contract_repository
        self.po_repository = po_repository
    
    def get_overall_statistics(self) -> Dict[str, Any]:
        """
        Get overall dashboard statistics.
        """
        # Get event statistics
        event_stats = self.event_service.get_event_statistics()
        
        # Get asset statistics
        total_assets = self.asset_repository.count()
        active_assets = self.asset_repository.count_by_status('active')
        assigned_assets = len([a for a in self.asset_repository.find_all() if a.status == 'assigned'])
        
        # Get assignment statistics
        total_assignments = self.assignment_repository.count()
        active_assignments = self.assignment_repository.count_by_status('active')
        
        # Get maintenance statistics
        total_tickets = self.maintenance_repository.count()
        open_tickets = self.maintenance_repository.count_by_status('open')
        overdue_tickets = len(self.maintenance_repository.find_overdue_tickets())
        
        # Get license statistics
        total_licenses = self.license_repository.count()
        active_licenses = self.license_repository.count_by_status('active')
        expiring_licenses = len(self.license_repository.find_expiring_soon(30))
        
        # Get procurement statistics
        total_contracts = self.contract_repository.count()
        active_contracts = self.contract_repository.count_by_status('active')
        total_pos = self.po_repository.count()
        pending_pos = self.po_repository.count_by_status('submitted')
        
        return {
            'assets': {
                'total': total_assets,
                'active': active_assets,
                'assigned': assigned_assets,
                'utilization_rate': (assigned_assets / total_assets * 100) if total_assets > 0 else 0
            },
            'assignments': {
                'total': total_assignments,
                'active': active_assignments,
                'completion_rate': (active_assignments / total_assignments * 100) if total_assignments > 0 else 0
            },
            'maintenance': {
                'total': total_tickets,
                'open': open_tickets,
                'overdue': overdue_tickets,
                'resolution_rate': self._calculate_resolution_rate()
            },
            'licenses': {
                'total': total_licenses,
                'active': active_licenses,
                'expiring_soon': expiring_licenses,
                'compliance_rate': (active_licenses / total_licenses * 100) if total_licenses > 0 else 0
            },
            'procurement': {
                'contracts': {
                    'total': total_contracts,
                    'active': active_contracts
                },
                'purchase_orders': {
                    'total': total_pos,
                    'pending': pending_pos
                }
            },
            'events': event_stats
        }
    
    def get_recent_activity(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get recent activity from events.
        """
        # Get events from the last 7 days
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        events = self.event_service.get_events_by_date_range(seven_days_ago, datetime.utcnow())
        
        # Sort by created_at descending and limit
        events.sort(key=lambda e: e.created_at, reverse=True)
        recent_events = events[:limit]
        
        return [event.to_dict() for event in recent_events]
    
    def get_critical_alerts(self) -> List[Dict[str, Any]]:
        """
        Get critical alerts from events.
        """
        critical_events = self.event_service.get_critical_events()
        
        alerts = []
        for event in critical_events:
            alerts.append({
                'event_id': str(event.id),
                'asset_id': str(event.asset_id),
                'title': event.title,
                'description': event.description,
                'event_type': event.event_type,
                'severity': event.severity,
                'created_at': event.created_at.isoformat() if event.created_at else None
            })
        
        return alerts
    
    def get_asset_trend_statistics(self, days: int = 30) -> Dict[str, Any]:
        """
        Get asset trend statistics over time.
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Get events within date range
        events = self.event_service.get_events_by_date_range(start_date, datetime.utcnow())
        
        # Count events by type
        created_count = len([e for e in events if e.event_type == EventType.CREATED.value])
        assigned_count = len([e for e in events if e.event_type == EventType.ASSIGNED.value])
        returned_count = len([e for e in events if e.event_type == EventType.RETURNED.value])
        retired_count = len([e for e in events if e.event_type == EventType.RETIRED.value])
        
        return {
            'period_days': days,
            'assets_created': created_count,
            'assets_assigned': assigned_count,
            'assets_returned': returned_count,
            'assets_retired': retired_count,
            'net_change': created_count - retired_count
        }
    
    def get_maintenance_trend_statistics(self, days: int = 30) -> Dict[str, Any]:
        """
        Get maintenance trend statistics over time.
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Get events within date range
        events = self.event_service.get_events_by_date_range(start_date, datetime.utcnow())
        
        # Count maintenance events
        maintenance_started = len([e for e in events if e.event_type == EventType.MAINTENANCE_STARTED.value])
        maintenance_completed = len([e for e in events if e.event_type == EventType.MAINTENANCE_COMPLETED.value])
        
        # Get current ticket statistics
        open_tickets = self.maintenance_repository.count_by_status('open')
        in_progress = self.maintenance_repository.count_by_status('in_progress')
        resolved = self.maintenance_repository.count_by_status('resolved')
        
        return {
            'period_days': days,
            'maintenance_started': maintenance_started,
            'maintenance_completed': maintenance_completed,
            'current_status': {
                'open': open_tickets,
                'in_progress': in_progress,
                'resolved': resolved
            }
        }
    
    def get_organization_asset_distribution(self) -> Dict[str, Any]:
        """
        Get asset distribution by organization.
        """
        assets = self.asset_repository.find_all()
        
        distribution = {}
        for asset in assets:
            direction_id = str(asset.direction_id) if asset.direction_id else 'unassigned'
            if direction_id not in distribution:
                distribution[direction_id] = 0
            distribution[direction_id] += 1
        
        return {
            'distribution': distribution,
            'total': len(assets)
        }
    
    def _calculate_resolution_rate(self) -> float:
        """Calculate maintenance ticket resolution rate."""
        total = self.maintenance_repository.count()
        resolved = self.maintenance_repository.count_by_status('resolved')
        closed = self.maintenance_repository.count_by_status('closed')
        
        if total == 0:
            return 0.0
        
        return ((resolved + closed) / total) * 100
    
    def get_dashboard_summary(self) -> Dict[str, Any]:
        """
        Get a comprehensive dashboard summary.
        """
        return {
            'overall': self.get_overall_statistics(),
            'recent_activity': self.get_recent_activity(limit=10),
            'critical_alerts': self.get_critical_alerts(),
            'asset_trends': self.get_asset_trend_statistics(days=30),
            'maintenance_trends': self.get_maintenance_trend_statistics(days=30),
            'organization_distribution': self.get_organization_asset_distribution()
        }
