from rest_framework import serializers
from organizations.models import Direction

class DirectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Direction
        fields = ['id', 'nom', 'responsable', 'created_at']
        read_only_fields = ['id', 'created_at']
