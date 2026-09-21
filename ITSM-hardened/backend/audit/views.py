import io
import openpyxl
from django.http import HttpResponse
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from audit.models import AuditLog
from audit.serializers import AuditLogSerializer
from audit.filters import AuditLogFilter
from authentication.permissions import IsSuperAdmin, IsAuditor


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Append-only log viewer viewset. Supports list/retrieve/export.
    No create/update/destroy methods allowed.
    """
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    filterset_class = AuditLogFilter
    search_fields = ['user_email', 'action', 'entity', 'entity_id', 'ip_address']
    ordering_fields = ['created_at']

    def get_permissions(self):
        return [permissions.IsAuthenticated(), (IsSuperAdmin | IsAuditor)()]

    @action(detail=False, methods=['get'])
    def export(self, request):
        queryset = self.filter_queryset(self.get_queryset())

        # Create Excel workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Journal d'Audit"

        # Headers
        headers = ["Date", "Utilisateur", "Action", "Entité", "ID Entité", "Adresse IP", "User Agent"]
        ws.append(headers)

        # Style headers
        header_font = openpyxl.styles.Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = openpyxl.styles.PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_num)
            cell.font = header_font
            cell.fill = header_fill

        # Write data
        for log in queryset:
            ws.append([
                log.created_at.strftime('%d/%m/%Y %H:%M:%S') if log.created_at else '',
                log.user_email or 'Système/Anonyme',
                log.action,
                log.entity,
                log.entity_id,
                log.ip_address or '',
                log.user_agent or ''
            ])

        # Adjust column widths
        for col in ws.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

        # Save to buffer
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        response = HttpResponse(buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="audit_logs_export.xlsx"'
        return response
