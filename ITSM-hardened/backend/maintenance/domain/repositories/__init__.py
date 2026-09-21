"""
Maintenance Domain Repositories
"""

from .maintenance_ticket_repository import MaintenanceTicketRepository
from .maintenance_history_repository import MaintenanceHistoryRepository

__all__ = [
    'MaintenanceTicketRepository',
    'MaintenanceHistoryRepository',
]
