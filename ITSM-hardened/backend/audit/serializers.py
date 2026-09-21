from rest_framework import serializers
from audit.models import AuditLog
from authentication.serializers import UserSerializer

class AuditLogSerializer(serializers.ModelSerializer):
    user_detail = UserSerializer(source='user', read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'user_detail', 'user_email', 'action', 
            'entity', 'entity_id', 'old_state', 'new_state', 
            'ip_address', 'user_agent', 'created_at'
        ]
        read_only_fields = ['__all__']
