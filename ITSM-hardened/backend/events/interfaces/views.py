"""
Event Views
API endpoints for querying asset events and timelines.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from events.infrastructure.models import AssetEvent, AssetTimeline


class AssetEventViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing asset events.
    Provides read-only access to the event store.
    """
    
    queryset = AssetEvent.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter events by asset_id if provided."""
        queryset = super().get_queryset()
        asset_id = self.request.query_params.get('asset_id')
        if asset_id:
            queryset = queryset.filter(asset_id=asset_id)
        event_type = self.request.query_params.get('event_type')
        if event_type:
            queryset = queryset.filter(event_type=event_type)
        return queryset
    
    @action(detail=False, methods=['get'])
    def by_asset(self, request):
        """Get all events for a specific asset."""
        asset_id = request.query_params.get('asset_id')
        if not asset_id:
            return Response(
                {'error': 'asset_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        events = self.queryset.filter(asset_id=asset_id)
        return Response([event.to_dict() for event in events])
    
    @action(detail=False, methods=['get'])
    def by_correlation(self, request):
        """Get all events with a specific correlation ID."""
        correlation_id = request.query_params.get('correlation_id')
        if not correlation_id:
            return Response(
                {'error': 'correlation_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        events = self.queryset.filter(correlation_id=correlation_id)
        return Response([event.to_dict() for event in events])


class AssetTimelineViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing asset timelines.
    Provides read-only access to asset timelines.
    """
    
    queryset = AssetTimeline.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter timelines by asset_id if provided."""
        queryset = super().get_queryset()
        asset_id = self.request.query_params.get('asset_id')
        if asset_id:
            queryset = queryset.filter(asset_id=asset_id)
        return queryset
    
    @action(detail=True, methods=['get'])
    def events(self, request, pk=None):
        """Get all events for a specific timeline."""
        timeline = self.get_object()
        events = AssetEvent.objects.filter(asset_id=timeline.asset_id)
        return Response([event.to_dict() for event in events])
