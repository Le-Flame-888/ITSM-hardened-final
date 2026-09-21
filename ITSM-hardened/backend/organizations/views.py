from rest_framework import viewsets, permissions
from organizations.models import Direction
from organizations.serializers import DirectionSerializer
from authentication.permissions import IsAdminDSI

class DirectionViewSet(viewsets.ModelViewSet):
    queryset = Direction.objects.all()
    serializer_class = DirectionSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsAdminDSI()]
        return [permissions.IsAuthenticated()]
