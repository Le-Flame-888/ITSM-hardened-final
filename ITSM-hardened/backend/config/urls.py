"""
SIGAI — Main URL Configuration
"""

from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from config.health import readiness
from rest_framework.routers import DefaultRouter

# View imports
from authentication.views import (
    CustomTokenObtainPairView,
    CustomTokenRefreshView,
    LogoutView,
    MeView,
    UserViewSet,
    PublicUserCreateView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    ChangePasswordView,
    MFASetupView,
    MFAVerifyView,
    MFADisableView
)
from organizations.views import DirectionViewSet
from assets.views import ActifViewSet, AttributionViewSet, LicenceViewSet, PieceJointeViewSet
from assets.advanced_views import ContratAlertsView, StockSituationView, PrintersView, EquipmentAgeView, ArchiveView, ReformeView, PVGarantieView
from audit.views import AuditLogViewSet
from notifications.views import NotificationViewSet, NotificationPreferenceViewSet, AlertTriggerViewSet
from dashboard.views import (
    DashboardStatsView,
    ParcParTypeView,
    ParcParDirectionView,
    GarantiesExpirationView,
    ExcelExportView,
    OSDistributionView,
    DepartmentStatisticsView
)

def api_status(request):
    return JsonResponse({
        "project": "SIGAI",
        "status": "running",
        "version": "1.0.0",
        "api_v1": "/api/v1/",
        "admin": "/admin/"
    })

# Register routers for standard viewsets
router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'directions', DirectionViewSet, basename='direction')
router.register(r'actifs', ActifViewSet, basename='actif')
router.register(r'attributions', AttributionViewSet, basename='attribution')
router.register(r'licences', LicenceViewSet, basename='licence')
router.register(r'pieces-jointes', PieceJointeViewSet, basename='piece-jointe')
router.register(r'audit-logs', AuditLogViewSet, basename='audit-log')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'notification-preferences', NotificationPreferenceViewSet, basename='notification-preference')
router.register(r'alerts', AlertTriggerViewSet, basename='alert')

# API URL patterns
api_patterns = [
    # Auth endpoints
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', CustomTokenRefreshView.as_view(), name='token_refresh'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/me/', MeView.as_view(), name='me'),
    path('auth/password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('auth/password-reset/', PasswordResetRequestView.as_view(), name='password_reset'),
    path('auth/change-password/', ChangePasswordView.as_view(), name='change_password'),
    
    # MFA endpoints
    path('auth/mfa/setup/', MFASetupView.as_view(), name='mfa_setup'),
    path('auth/mfa/verify/', MFAVerifyView.as_view(), name='mfa_verify'),
    path('auth/mfa/disable/', MFADisableView.as_view(), name='mfa_disable'),
    
    # Public registration
    path('users/register/', PublicUserCreateView.as_view(), name='public_register'),

    # Dashboard endpoints
    path('dashboard/stats/', DashboardStatsView.as_view(), name='dashboard_stats'),
    path('assets/advanced/stock-situation/', StockSituationView.as_view(), name='advanced_stock_situation'),
    path('assets/advanced/printers/', PrintersView.as_view(), name='advanced_printers'),
    path('assets/advanced/equipment-age/', EquipmentAgeView.as_view(), name='advanced_equipment_age'),
    path('assets/advanced/archive/', ArchiveView.as_view(), name='advanced_archive'),
    path('assets/advanced/reforme/', ReformeView.as_view(), name='advanced_reforme'),
    path('assets/advanced/pv-garantie/', PVGarantieView.as_view(), name='advanced_pv_garantie'),
    path('assets/advanced/contrat-alerts/', ContratAlertsView.as_view(), name='advanced_contrat_alerts'),
    path('dashboard/parc-par-type/', ParcParTypeView.as_view(), name='dashboard_parc_par_type'),
    path('dashboard/parc-par-direction/', ParcParDirectionView.as_view(), name='dashboard_parc_par_direction'),
    path('dashboard/garanties-expiration/', GarantiesExpirationView.as_view(), name='dashboard_garanties_expiration'),
    path('dashboard/os-distribution/', OSDistributionView.as_view(), name='dashboard_os_distribution'),
    path('dashboard/department-statistics/', DepartmentStatisticsView.as_view(), name='dashboard_department_statistics'),
    path('reports/export-excel/', ExcelExportView.as_view(), name='export_excel'),

    # Router viewsets
    path('', include(router.urls)),
]

urlpatterns = [
    path('healthz/', readiness, name='readiness'),
    path('', api_status, name='api-status'),
    path('admin/', admin.site.urls),
    path('api/v1/', include((api_patterns, 'v1'))),
]
