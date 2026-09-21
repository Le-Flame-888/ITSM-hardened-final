from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
import re
from django.http import HttpResponse
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

from assets.models import Actif, Attribution, Licence
from assets.access import (
    is_globally_scoped,
    require_user_direction,
    scope_assets,
    scope_licences,
)
from organizations.models import Direction

class DashboardStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        base_actifs = scope_assets(Actif.objects.all(), user)

        total_assets = base_actifs.count()
        in_stock = base_actifs.filter(statut=Actif.Statut.EN_STOCK).count()
        assigned = base_actifs.filter(statut=Actif.Statut.ATTRIBUE).count()
        faulty = base_actifs.filter(statut=Actif.Statut.EN_PANNE).count()
        reformed = base_actifs.filter(statut=Actif.Statut.REFORME).count()

        # Expiration warranty check (<30 days)
        today = timezone.now().date()
        trente_jours_plus_tard = today + timedelta(days=30)
        expiring_warranty = base_actifs.filter(
            fin_garantie__gte=today,
            fin_garantie__lte=trente_jours_plus_tard
        ).count()

        # Expiration license check (<30 days)
        expiring_licence_qs = scope_licences(
            Licence.objects.filter(
                date_expiration__gte=today,
                date_expiration__lte=trente_jours_plus_tard
            ),
            user,
        )
        expiring_licenses = expiring_licence_qs.count()

        # Acquisitions last 12 months
        one_year_ago = today - timedelta(days=365)
        acquisitions_raw = base_actifs.filter(date_achat__gte=one_year_ago)\
            .values('date_achat')\
            .order_by('date_achat')
        
        # Group by month
        acquisitions_by_month = {}
        for item in acquisitions_raw:
            date_val = item['date_achat']
            month_str = date_val.strftime('%Y-%m')
            acquisitions_by_month[month_str] = acquisitions_by_month.get(month_str, 0) + 1

        acquisitions_data = [
            {"month": m, "count": count} 
            for m, count in sorted(acquisitions_by_month.items())
        ]

        # OS Distribution widget (parse OS from notes or standard text or define custom rules)
        # We can scan the notes or model name for 'win11', 'windows 10', 'linux', 'macos'
        os_counts = {
            "Windows 11": 0,
            "Windows 10": 0,
            "Linux": 0,
            "macOS": 0,
            "Autre": 0
        }
        for asset in base_actifs:
            notes_str = (asset.notes or "").lower()
            modele_str = (asset.modele or "").lower()
            text_to_scan = f"{notes_str} {modele_str}"
            
            if "win" in text_to_scan and "11" in text_to_scan:
                os_counts["Windows 11"] += 1
            elif "win" in text_to_scan and "10" in text_to_scan:
                os_counts["Windows 10"] += 1
            elif "linux" in text_to_scan or "ubuntu" in text_to_scan or "debian" in text_to_scan:
                os_counts["Linux"] += 1
            elif "mac" in text_to_scan or "osx" in text_to_scan or "macos" in text_to_scan:
                os_counts["macOS"] += 1
            else:
                os_counts["Autre"] += 1

        os_data = [{"os": name, "count": count} for name, count in os_counts.items() if count > 0]

        return Response({
            "kpis": {
                "total_assets": total_assets,
                "in_stock": in_stock,
                "assigned": assigned,
                "faulty": faulty,
                "reformed": reformed,
                "expiring_warranty": expiring_warranty,
                "expiring_licenses": expiring_licenses
            },
            "acquisitions_trend": acquisitions_data,
            "os_distribution": os_data
        })


class ParcParTypeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        queryset = scope_assets(Actif.objects.all(), user)

        counts = queryset.values('type').annotate(count=Count('id')).order_by('-count')
        # Map back to display names
        types_map = dict(Actif.Type.choices)
        data = [
            {"type": item['type'], "label": types_map.get(item['type'], item['type']), "count": item['count']}
            for item in counts
        ]
        return Response(data)


class ParcParDirectionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Only relevant for Admin DSI and Auditeur
        # Chef service sees only their own direction, so not much to compare, but we still allow it
        user = request.user
        queryset = scope_assets(Actif.objects.all(), user)

        counts = queryset.values('direction__nom').annotate(count=Count('id')).order_by('-count')
        data = [
            {"direction": item['direction__nom'] or "Non spécifiée", "count": item['count']}
            for item in counts
        ]
        return Response(data)


class GarantiesExpirationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        today = timezone.now().date()
        trente_jours_plus_tard = today + timedelta(days=30)

        # Asset warranties
        actifs_qs = scope_assets(
            Actif.objects.filter(
                fin_garantie__gte=today,
                fin_garantie__lte=trente_jours_plus_tard
            ),
            user,
        )

        actifs_data = [
            {
                "id": str(actif.id),
                "type": actif.get_type_display(),
                "marque": actif.marque,
                "modele": actif.modele,
                "numero_serie": actif.numero_serie,
                "fin_garantie": actif.fin_garantie.strftime('%Y-%m-%d'),
                "jours_restants": (actif.fin_garantie - today).days
            }
            for actif in actifs_qs
        ]

        # License expirations
        licences_qs = scope_licences(
            Licence.objects.filter(
                date_expiration__gte=today,
                date_expiration__lte=trente_jours_plus_tard
            ),
            user,
        )

        licences_data = [
            {
                "id": str(licence.id),
                "nom_logiciel": licence.nom_logiciel,
                "editeur": licence.editeur,
                "date_expiration": licence.date_expiration.strftime('%Y-%m-%d'),
                "jours_restants": (licence.date_expiration - today).days,
                "actif_associe": str(licence.actif) if licence.actif else None
            }
            for licence in licences_qs
        ]

        return Response({
            "garanties_expirees": actifs_data,
            "licences_expirees": licences_data
        })


class ExcelExportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        queryset = scope_assets(Actif.objects.all(), user)

        # Create Excel workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Inventaire des Actifs"

        # Define styles
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        # Define headers
        headers = [
            "N° de Série",
            "Marque",
            "Modèle",
            "Type",
            "Numéro d'inventaire",
            "Statut",
            "Direction",
            "Affectation 1",
            "Affectation 2",
            "Affectation 3",
            "Entité",
            "Origine",
            "Société/Fournisseur",
            "Marché/BC",
            "Date d'achat",
            "Fin de garantie",
            "Localisation",
            "Notes"
        ]

        # Write headers
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = border

        # Write data
        for row_num, actif in enumerate(queryset, 2):
            ws.cell(row=row_num, column=1, value=actif.numero_serie or "")
            ws.cell(row=row_num, column=2, value=actif.marque or "")
            ws.cell(row=row_num, column=3, value=actif.modele or "")
            ws.cell(row=row_num, column=4, value=actif.get_type_display())
            ws.cell(row=row_num, column=5, value=actif.numero_inventaire or "")
            ws.cell(row=row_num, column=6, value=actif.get_statut_display())
            ws.cell(row=row_num, column=7, value=str(actif.direction.nom) if actif.direction else "")
            ws.cell(row=row_num, column=8, value=actif.affectation_1 or "")
            ws.cell(row=row_num, column=9, value=actif.affectation_2 or "")
            ws.cell(row=row_num, column=10, value=actif.affectation_3 or "")
            ws.cell(row=row_num, column=11, value=actif.entite or "")
            ws.cell(row=row_num, column=12, value=actif.origine or "")
            ws.cell(row=row_num, column=13, value=actif.fournisseur.nom if actif.fournisseur else "")
            ws.cell(row=row_num, column=14, value=actif.marche_bc or "")
            ws.cell(row=row_num, column=15, value=actif.date_achat.strftime('%Y-%m-%d') if actif.date_achat else "")
            ws.cell(row=row_num, column=16, value=actif.fin_garantie.strftime('%Y-%m-%d') if actif.fin_garantie else "")
            ws.cell(row=row_num, column=17, value=actif.localisation or "")
            ws.cell(row=row_num, column=18, value=actif.notes or "")

        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        # Prepare response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="inventaire_actifs.xlsx"'
        wb.save(response)
        return response


class OSDistributionView(APIView):
    """Dedicated view for assets by operating system distribution"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        base_actifs = scope_assets(Actif.objects.all(), user)

        # OS Distribution - parse OS from notes and model name
        os_counts = {
            "Windows 11": 0,
            "Windows 10": 0,
            "Windows Server": 0,
            "Linux": 0,
            "macOS": 0,
            "Autre": 0
        }
        
        for asset in base_actifs:
            notes_str = (asset.notes or "").lower()
            modele_str = (asset.modele or "").lower()
            marque_str = (asset.marque or "").lower()
            text_to_scan = f"{notes_str} {modele_str} {marque_str}"
            
            if "win" in text_to_scan and "11" in text_to_scan:
                os_counts["Windows 11"] += 1
            elif "win" in text_to_scan and "10" in text_to_scan:
                os_counts["Windows 10"] += 1
            elif "win" in text_to_scan and ("server" in text_to_scan or "srv" in text_to_scan):
                os_counts["Windows Server"] += 1
            elif "linux" in text_to_scan or "ubuntu" in text_to_scan or "debian" in text_to_scan or "centos" in text_to_scan:
                os_counts["Linux"] += 1
            elif "mac" in text_to_scan or "osx" in text_to_scan or "macos" in text_to_scan:
                os_counts["macOS"] += 1
            else:
                os_counts["Autre"] += 1

        os_data = [{"os": name, "count": count} for name, count in os_counts.items() if count > 0]
        
        return Response({
            "os_distribution": os_data,
            "total_assets": base_actifs.count()
        })


class DepartmentStatisticsView(APIView):
    """Detailed department statistics including assets, users, and attributions"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from authentication.models import CustomUser
        
        user = request.user
        base_actifs = scope_assets(Actif.objects.all(), user)
        base_users = CustomUser.objects.all()

        # Get all directions
        directions = Direction.objects.all()
        if not is_globally_scoped(user):
            direction_id = require_user_direction(user)
            base_users = base_users.filter(direction_id=direction_id)
            directions = directions.filter(id=direction_id)

        department_stats = []
        
        for direction in directions:
            # Assets by this direction
            assets_count = base_actifs.filter(direction=direction).count()
            
            # Assets by status for this direction
            assets_by_status = {}
            for status_choice in Actif.Statut.choices:
                status_key = status_choice[0]
                status_label = status_choice[1]
                count = base_actifs.filter(direction=direction, statut=status_key).count()
                if count > 0:
                    assets_by_status[status_label] = count
            
            # Assets by type for this direction
            assets_by_type = {}
            for type_choice in Actif.Type.choices:
                type_key = type_choice[0]
                type_label = type_choice[1]
                count = base_actifs.filter(direction=direction, type=type_key).count()
                if count > 0:
                    assets_by_type[type_label] = count
            
            # Users in this direction
            users_count = base_users.filter(direction=direction).count()
            
            # Active attributions for this direction
            active_attributions = Attribution.objects.filter(
                actif__direction=direction,
                date_fin__isnull=True
            ).count()
            
            # Total attributions for this direction
            total_attributions = Attribution.objects.filter(
                actif__direction=direction
            ).count()
            
            # Expiring warranties for this direction
            today = timezone.now().date()
            thirty_days_later = today + timedelta(days=30)
            expiring_warranties = base_actifs.filter(
                direction=direction,
                fin_garantie__gte=today,
                fin_garantie__lte=thirty_days_later
            ).count()
            
            department_stats.append({
                "direction_id": str(direction.id),
                "direction_name": direction.nom,
                "assets_count": assets_count,
                "assets_by_status": assets_by_status,
                "assets_by_type": assets_by_type,
                "users_count": users_count,
                "active_attributions": active_attributions,
                "total_attributions": total_attributions,
                "expiring_warranties": expiring_warranties
            })
        
        return Response({
            "department_statistics": department_stats,
            "total_departments": len(department_stats)
        })
