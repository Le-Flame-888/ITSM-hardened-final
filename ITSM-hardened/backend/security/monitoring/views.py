from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from security.audit.models import ImmutableAuditLog
from security.compliance.models import ComplianceFramework

class SecurityDashboardAPIView(APIView):
    """
    Fournit les métriques pour le tableau de bord de sécurité.
    Uniquement accessible aux administrateurs.
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        # Statistiques factices pour l'instant
        recent_events = ImmutableAuditLog.objects.count()
        frameworks = ComplianceFramework.objects.count()
        
        return Response({
            "audit_events_count": recent_events,
            "compliance_frameworks_tracked": frameworks,
            "status": "SECURE",
            "active_alerts": 0
        })
