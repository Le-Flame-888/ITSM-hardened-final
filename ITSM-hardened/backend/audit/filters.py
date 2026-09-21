import django_filters
from audit.models import AuditLog

class AuditLogFilter(django_filters.FilterSet):
    date_debut = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    date_fin = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = AuditLog
        fields = {
            'user': ['exact'],
            'action': ['exact'],
            'entity': ['exact'],
            'entity_id': ['exact'],
        }
