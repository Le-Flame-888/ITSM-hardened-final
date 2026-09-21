from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, decorators
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count
from django.http import HttpResponse
import io
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from assets.models import Actif, Contrat
from authentication.permissions import IsAdminUser

class ContratAlertsView(APIView):
    """
    Returns alerts for contracts expiring in less than 7 days
    """
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]

    def get(self, request):
        today = timezone.now().date()
        one_week_from_now = today + timedelta(days=7)
        
        # Expiring contracts (where date_fin is between today and 7 days from now)
        expiring = Contrat.objects.filter(date_fin__range=[today, one_week_from_now])
        
        data = []
        for c in expiring:
            days_left = (c.date_fin - today).days
            data.append({
                "id": str(c.id),
                "numero_contrat": c.numero_contrat,
                "fournisseur_nom": c.fournisseur.nom,
                "date_fin": c.date_fin.strftime("%Y-%m-%d"),
                "type_contrat": c.type_contrat,
                "days_left": days_left
            })
            
        return Response(data, status=status.HTTP_200_OK)

class StockSituationView(APIView):
    """
    Returns statistical summary of assets with status 'en_stock'
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        export_format = request.query_params.get('export')
        table_format = request.query_params.get('format')
        
        if export_format == 'xlsx':
            return self.export_xlsx(request)
        elif export_format == 'pdf':
            return self.export_pdf(request)
        elif table_format == 'table':
            return Response(self.get_stock_data(), status=status.HTTP_200_OK)
        
        # Count by asset type
        by_type = Actif.objects.filter(statut='en_stock').values('type').annotate(count=Count('id'))
        
        # Count by direction
        by_direction = Actif.objects.filter(statut='en_stock').values('direction__nom').annotate(count=Count('id'))
        
        # Total counts by status to give overview
        by_status = Actif.objects.values('statut').annotate(count=Count('id'))
        
        return Response({
            "by_type": list(by_type),
            "by_direction": [
                {"direction": d['direction__nom'] or "Non spécifiée", "count": d['count']}
                for d in by_direction
            ],
            "by_status": list(by_status)
        }, status=status.HTTP_200_OK)

class PrintersView(APIView):
    """
    Returns printers data for export
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        export_format = request.query_params.get('export')
        
        if export_format == 'xlsx':
            return self.export_xlsx(request)
        elif export_format == 'pdf':
            return self.export_pdf(request)
        
        # Get printers data
        printers = Actif.objects.filter(type='imprimante')
        status_filter = request.query_params.get('statut')
        if status_filter:
            printers = printers.filter(statut=status_filter)
        
        data = []
        for printer in printers:
            data.append({
                'marque': printer.marque,
                'modele': printer.modele,
                'numero_serie': printer.numero_serie,
                'numero_inventaire': printer.numero_inventaire or '',
                'localisation': printer.localisation or '',
                'statut': printer.get_statut_display()
            })
        
        return Response(data, status=status.HTTP_200_OK)

    def export_xlsx(self, request):
        """Export printers to Excel"""
        printers = Actif.objects.filter(type='imprimante')
        status_filter = request.query_params.get('statut')
        if status_filter:
            printers = printers.filter(statut=status_filter)
        
        # Create Excel workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Imprimantes"
        
        # Headers
        headers = ["Modèle / Marque", "N° Série", "N° Inventaire", "Localisation", "Statut"]
        ws.append(headers)
        
        # Style headers
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_num)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="left", vertical="center")
        
        # Write data
        for printer in printers:
            ws.append([
                f"{printer.marque} {printer.modele}",
                printer.numero_serie,
                printer.numero_inventaire or '',
                printer.localisation or '',
                printer.get_statut_display()
            ])
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 20
        ws.column_dimensions['E'].width = 15
        
        # Save to virtual file
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="imprimantes.xlsx"'
        return response

    def export_pdf(self, request):
        """Export printers to PDF"""
        printers = Actif.objects.filter(type='imprimante')
        status_filter = request.query_params.get('statut')
        if status_filter:
            printers = printers.filter(statut=status_filter)
        
        # Create PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
        elements = []
        
        # Title
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#0F172A'),
            spaceAfter=20,
            alignment=1
        )
        elements.append(Paragraph("Liste des Imprimantes", title_style))
        elements.append(Spacer(1, 12))
        
        # Date
        date_style = ParagraphStyle(
            'Date',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.gray,
            alignment=1
        )
        from datetime import datetime
        elements.append(Paragraph(f"Exporté le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", date_style))
        elements.append(Spacer(1, 20))
        
        # Table data
        headers = ["Modèle / Marque", "N° Série", "N° Inventaire", "Localisation", "Statut"]
        table_data = [headers]
        
        for printer in printers:
            table_data.append([
                f"{printer.marque} {printer.modele}",
                printer.numero_serie,
                printer.numero_inventaire or '',
                printer.localisation or '',
                printer.get_statut_display()
            ])
        
        # Create table
        from reportlab.lib.units import inch
        table = Table(table_data, colWidths=[2.5*inch, 1.2*inch, 1*inch, 1.5*inch, 1*inch], repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        elements.append(table)
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="imprimantes.pdf"'
        return response

class EquipmentAgeView(APIView):
    """
    Returns equipment age data for export
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        export_format = request.query_params.get('export')
        
        if export_format == 'xlsx':
            return self.export_xlsx(request)
        elif export_format == 'pdf':
            return self.export_pdf(request)
        
        # Get all assets with age calculation
        assets = Actif.objects.all()
        data = []
        
        for asset in assets:
            age_data = self.calculate_age(asset.date_achat)
            data.append({
                'marque': asset.marque,
                'modele': asset.modele,
                'numero_serie': asset.numero_serie,
                'type': asset.get_type_display(),
                'date_achat': asset.date_achat.strftime('%d/%m/%Y') if asset.date_achat else 'N/A',
                'age': age_data['text'],
                'statut_obsolescence': self.get_obsolescence_status(age_data['years'])
            })
        
        return Response(data, status=status.HTTP_200_OK)

    def calculate_age(self, date_str):
        """Calculate age from purchase date"""
        if not date_str:
            return {'years': 0, 'months': 0, 'totalMonths': 0, 'text': 'N/A'}
        from datetime import datetime
        purchase_date = date_str if isinstance(date_str, datetime) else datetime.combine(date_str, datetime.min.time())
        today = datetime.now()
        
        years = today.year - purchase_date.year
        months = today.month - purchase_date.month
        
        if months < 0:
            years -= 1
            months += 12
        
        total_months = years * 12 + months
        if years > 0:
            text = f"{years} an{'s' if years > 1 else ''} {months if months > 0 else ''}"
        else:
            text = f"{months} mois"
        
        return {'years': years, 'months': months, 'totalMonths': total_months, 'text': text}

    def get_obsolescence_status(self, years):
        """Get obsolescence status based on age"""
        if years >= 5:
            return 'Obsolète'
        elif years >= 3:
            return 'Moyen'
        else:
            return 'Récent'

    def export_xlsx(self, request):
        """Export equipment age to Excel"""
        assets = Actif.objects.all()
        
        # Create Excel workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Âge des Équipements"
        
        # Headers
        headers = ["Actif", "Type", "Date d'achat", "Âge actuel", "Statut Obsolescence"]
        ws.append(headers)
        
        # Style headers
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_num)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="left", vertical="center")
        
        # Write data
        for asset in assets:
            age_data = self.calculate_age(asset.date_achat)
            ws.append([
                f"{asset.marque} {asset.modele}",
                asset.get_type_display(),
                asset.date_achat.strftime('%d/%m/%Y') if asset.date_achat else 'N/A',
                age_data['text'],
                self.get_obsolescence_status(age_data['years'])
            ])
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 20
        
        # Save to virtual file
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="age_equipements.xlsx"'
        return response

    def export_pdf(self, request):
        """Export equipment age to PDF"""
        assets = Actif.objects.all()
        
        # Create PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
        elements = []
        
        # Title
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#0F172A'),
            spaceAfter=20,
            alignment=1
        )
        elements.append(Paragraph("Âge des Équipements", title_style))
        elements.append(Spacer(1, 12))
        
        # Date
        date_style = ParagraphStyle(
            'Date',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.gray,
            alignment=1
        )
        from datetime import datetime
        elements.append(Paragraph(f"Exporté le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", date_style))
        elements.append(Spacer(1, 20))
        
        # Table data
        headers = ["Actif", "Type", "Date d'achat", "Âge actuel", "Statut Obsolescence"]
        table_data = [headers]
        
        for asset in assets:
            age_data = self.calculate_age(asset.date_achat)
            table_data.append([
                f"{asset.marque} {asset.modele}",
                asset.get_type_display(),
                asset.date_achat.strftime('%d/%m/%Y') if asset.date_achat else 'N/A',
                age_data['text'],
                self.get_obsolescence_status(age_data['years'])
            ])
        
        # Create table
        from reportlab.lib.units import inch
        table = Table(table_data, colWidths=[2.5*inch, 1*inch, 1*inch, 1*inch, 1.5*inch], repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        elements.append(table)
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="age_equipements.pdf"'
        return response

class ArchiveView(APIView):
    """
    Returns archived assets data for export
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        export_format = request.query_params.get('export')
        
        if export_format == 'xlsx':
            return self.export_xlsx(request)
        elif export_format == 'pdf':
            return self.export_pdf(request)
        
        # Get archived assets
        archived = Actif.objects.filter(statut__in=['reforme', 'perdu', 'vole', 'hors_service'])
        status_filter = request.query_params.get('statut')
        if status_filter:
            archived = archived.filter(statut=status_filter)
        
        data = []
        for item in archived:
            data.append({
                'marque': item.marque,
                'modele': item.modele,
                'numero_serie': item.numero_serie,
                'numero_inventaire': item.numero_inventaire or '',
                'marche_bc': item.marche_bc or '',
                'date_achat': item.date_achat.strftime('%d/%m/%Y') if item.date_achat else 'N/A',
                'statut': self.get_status_display(item.statut)
            })
        
        return Response(data, status=status.HTTP_200_OK)

    def get_status_display(self, statut):
        """Get display text for status"""
        status_map = {
            'reforme': 'Réformé',
            'hors_service': 'Hors Service',
            'perdu': 'Perdu',
            'vole': 'Volé'
        }
        return status_map.get(statut, statut)

    def export_xlsx(self, request):
        """Export archived assets to Excel"""
        archived = Actif.objects.filter(statut__in=['reforme', 'perdu', 'vole', 'hors_service'])
        status_filter = request.query_params.get('statut')
        if status_filter:
            archived = archived.filter(statut=status_filter)
        
        # Create Excel workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Archives du Parc"
        
        # Headers
        headers = ["Matériel", "Numéro Série / Inv", "Marché / BC", "Date d'achat", "État Historique"]
        ws.append(headers)
        
        # Style headers
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_num)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="left", vertical="center")
        
        # Write data
        for item in archived:
            ws.append([
                f"{item.marque} {item.modele}",
                f"{item.numero_serie} / {item.numero_inventaire or '-'}",
                item.marche_bc or 'N/A',
                item.date_achat.strftime('%d/%m/%Y') if item.date_achat else 'N/A',
                self.get_status_display(item.statut)
            ])
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 25
        ws.column_dimensions['C'].width = 20
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 20
        
        # Save to virtual file
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="archives_parc.xlsx"'
        return response

    def export_pdf(self, request):
        """Export archived assets to PDF"""
        archived = Actif.objects.filter(statut__in=['reforme', 'perdu', 'vole', 'hors_service'])
        status_filter = request.query_params.get('statut')
        if status_filter:
            archived = archived.filter(statut=status_filter)
        
        # Create PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
        elements = []
        
        # Title
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#0F172A'),
            spaceAfter=20,
            alignment=1
        )
        elements.append(Paragraph("Archives du Parc", title_style))
        elements.append(Spacer(1, 12))
        
        # Date
        date_style = ParagraphStyle(
            'Date',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.gray,
            alignment=1
        )
        from datetime import datetime
        elements.append(Paragraph(f"Exporté le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", date_style))
        elements.append(Spacer(1, 20))
        
        # Table data
        headers = ["Matériel", "Numéro Série / Inv", "Marché / BC", "Date d'achat", "État Historique"]
        table_data = [headers]
        
        for item in archived:
            table_data.append([
                f"{item.marque} {item.modele}",
                f"{item.numero_serie} / {item.numero_inventaire or '-'}",
                item.marche_bc or 'N/A',
                item.date_achat.strftime('%d/%m/%Y') if item.date_achat else 'N/A',
                self.get_status_display(item.statut)
            ])
        
        # Create table
        from reportlab.lib.units import inch
        table = Table(table_data, colWidths=[2.5*inch, 2*inch, 1.5*inch, 1*inch, 1.5*inch], repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        elements.append(table)
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="archives_parc.pdf"'
        return response

class ReformeView(APIView):
    """
    Returns reformed assets data for export
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        export_format = request.query_params.get('export')
        
        if export_format == 'xlsx':
            return self.export_xlsx(request)
        elif export_format == 'pdf':
            return self.export_pdf(request)
        
        # Get reformed assets
        reformed = Actif.objects.filter(statut='reforme')
        
        data = []
        for item in reformed:
            data.append({
                'marque': item.marque,
                'modele': item.modele,
                'numero_serie': item.numero_serie,
                'type': item.get_type_display(),
                'date_achat': item.date_achat.strftime('%d/%m/%Y') if item.date_achat else 'N/A',
                'statut': 'Réformé'
            })
        
        return Response(data, status=status.HTTP_200_OK)

    def export_xlsx(self, request):
        """Export reformed assets to Excel"""
        reformed = Actif.objects.filter(statut='reforme')
        
        # Create Excel workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Gestion des Réformes"
        
        # Headers
        headers = ["Matériel", "Type", "Date d'achat", "État"]
        ws.append(headers)
        
        # Style headers
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_num)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="left", vertical="center")
        
        # Write data
        for item in reformed:
            ws.append([
                f"{item.marque} {item.modele}",
                item.get_type_display(),
                item.date_achat.strftime('%d/%m/%Y') if item.date_achat else 'N/A',
                'Réformé'
            ])
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        
        # Save to virtual file
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="reformes.xlsx"'
        return response

    def export_pdf(self, request):
        """Export reformed assets to PDF"""
        reformed = Actif.objects.filter(statut='reforme')
        
        # Create PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
        elements = []
        
        # Title
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#0F172A'),
            spaceAfter=20,
            alignment=1
        )
        elements.append(Paragraph("Gestion des Réformes", title_style))
        elements.append(Spacer(1, 12))
        
        # Date
        date_style = ParagraphStyle(
            'Date',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.gray,
            alignment=1
        )
        from datetime import datetime
        elements.append(Paragraph(f"Exporté le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", date_style))
        elements.append(Spacer(1, 20))
        
        # Table data
        headers = ["Matériel", "Type", "Date d'achat", "État"]
        table_data = [headers]
        
        for item in reformed:
            table_data.append([
                f"{item.marque} {item.modele}",
                item.get_type_display(),
                item.date_achat.strftime('%d/%m/%Y') if item.date_achat else 'N/A',
                'Réformé'
            ])
        
        # Create table
        from reportlab.lib.units import inch
        table = Table(table_data, colWidths=[2.5*inch, 1.5*inch, 1*inch, 1*inch], repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        elements.append(table)
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="reformes.pdf"'
        return response

class PVGarantieView(APIView):
    """
    Returns warranty and PV data for export
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        export_format = request.query_params.get('export')
        
        if export_format == 'xlsx':
            return self.export_xlsx(request)
        elif export_format == 'pdf':
            return self.export_pdf(request)
        
        # Get all assets with warranty info
        assets = Actif.objects.all()
        data = []
        
        for asset in assets:
            warranty_status = self.calculate_warranty_status(asset.fin_garantie)
            data.append({
                'marque': asset.marque,
                'modele': asset.modele,
                'numero_serie': asset.numero_serie,
                'fin_garantie': asset.fin_garantie.strftime('%d/%m/%Y') if asset.fin_garantie else 'N/A',
                'etat_garantie': warranty_status['text']
            })
        
        return Response(data, status=status.HTTP_200_OK)

    def calculate_warranty_status(self, fin_garantie):
        """Calculate warranty status"""
        if not fin_garantie:
            return {'status': 'none', 'text': 'N/A'}
        from datetime import datetime
        today = datetime.now().date()
        
        if fin_garantie < today:
            return {'status': 'expired', 'text': 'Expirée'}
        
        diff_days = (fin_garantie - today).days
        
        if diff_days <= 30:
            return {'status': 'warning', 'text': f'Expire dans {diff_days} j'}
        
        return {'status': 'valid', 'text': 'Active'}

    def export_xlsx(self, request):
        """Export warranty data to Excel"""
        assets = Actif.objects.all()
        
        # Create Excel workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Garanties & PV"
        
        # Headers
        headers = ["Équipement", "Fin Garantie", "État Garantie"]
        ws.append(headers)
        
        # Style headers
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_num)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="left", vertical="center")
        
        # Write data
        for asset in assets:
            warranty_status = self.calculate_warranty_status(asset.fin_garantie)
            ws.append([
                f"{asset.marque} {asset.modele} ({asset.numero_serie})",
                asset.fin_garantie.strftime('%d/%m/%Y') if asset.fin_garantie else 'N/A',
                warranty_status['text']
            ])
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 40
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 20
        
        # Save to virtual file
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="garanties_pv.xlsx"'
        return response

    def export_pdf(self, request):
        """Export warranty data to PDF"""
        assets = Actif.objects.all()
        
        # Create PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
        elements = []
        
        # Title
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#0F172A'),
            spaceAfter=20,
            alignment=1
        )
        elements.append(Paragraph("Garanties & PV de Réception", title_style))
        elements.append(Spacer(1, 12))
        
        # Date
        date_style = ParagraphStyle(
            'Date',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.gray,
            alignment=1
        )
        from datetime import datetime
        elements.append(Paragraph(f"Exporté le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", date_style))
        elements.append(Spacer(1, 20))
        
        # Table data
        headers = ["Équipement", "Fin Garantie", "État Garantie"]
        table_data = [headers]
        
        for asset in assets:
            warranty_status = self.calculate_warranty_status(asset.fin_garantie)
            table_data.append([
                f"{asset.marque} {asset.modele} ({asset.numero_serie})",
                asset.fin_garantie.strftime('%d/%m/%Y') if asset.fin_garantie else 'N/A',
                warranty_status['text']
            ])
        
        # Create table
        from reportlab.lib.units import inch
        table = Table(table_data, colWidths=[3*inch, 1.2*inch, 1.5*inch], repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        elements.append(table)
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="garanties_pv.pdf"'
        return response

class StockSituationView(APIView):
    """
    Returns statistical summary of assets with status 'en_stock'
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        export_format = request.query_params.get('export')
        table_format = request.query_params.get('format')
        
        if export_format == 'xlsx':
            return self.export_xlsx(request)
        elif export_format == 'pdf':
            return self.export_pdf(request)
        elif table_format == 'table':
            return Response(self.get_stock_data(), status=status.HTTP_200_OK)
        
        # Return complete stock data matching the export
        stock_data = self.get_stock_data()
        
        # Also return by_status for the overview cards
        by_status = Actif.objects.values('statut').annotate(count=Count('id'))
        
        return Response({
            "stock_table": stock_data,
            "by_status": list(by_status)
        }, status=status.HTTP_200_OK)

    def get_stock_data(self):
        """Get stock situation data aggregated by asset type"""
        # Get all asset types
        asset_types = Actif.objects.values('type').distinct()
        
        data = []
        total_en_stock = 0
        total_sortie = 0
        total_global = 0
        
        type_display_mapping = {
            'PC': 'PC Portable',
            'serveur': 'Serveur stockage',
            'imprimante': 'Imprimante',
            'scanner': 'Scanner',
            'routeur': 'Routeur',
            'switch': 'Switch',
            'autre': 'Autre'
        }
        
        for asset_type in asset_types:
            type_value = asset_type['type']
            en_stock_count = Actif.objects.filter(type=type_value, statut='en_stock').count()
            sortie_count = Actif.objects.filter(type=type_value, statut='attribue').count()
            total_count = en_stock_count + sortie_count
            
            total_en_stock += en_stock_count
            total_sortie += sortie_count
            total_global += total_count
            
            display_name = type_display_mapping.get(type_value, type_value.upper())
            
            data.append({
                'type': display_name,
                'en_stock': en_stock_count,
                'sortie': sortie_count,
                'total': total_count
            })
        
        # Add total row
        data.append({
            'type': 'Total',
            'en_stock': total_en_stock,
            'sortie': total_sortie,
            'total': total_global
        })
        
        return data

    @decorators.action(detail=False, methods=['get'])
    def export_xlsx(self, request):
        """Export stock situation to Excel"""
        data = self.get_stock_data()
        
        # Create Excel workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Situation du Stock"
        
        # Headers
        headers = ["Étiquettes de ligne", "En stock", "Sortie", "Total"]
        ws.append(headers)
        
        # Style headers
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_num)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # Write data
        for row_data in data:
            ws.append([
                row_data['type'],
                row_data['en_stock'],
                row_data['sortie'],
                row_data['total']
            ])
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        
        # Save to virtual file
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="situation_stock.xlsx"'
        return response

    @decorators.action(detail=False, methods=['get'])
    def export_pdf(self, request):
        """Export stock situation to PDF"""
        data = self.get_stock_data()
        
        # Create PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
        elements = []
        
        # Title
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#0F172A'),
            spaceAfter=20,
            alignment=1  # Center
        )
        elements.append(Paragraph("Situation du Stock", title_style))
        elements.append(Spacer(1, 12))
        
        # Date
        date_style = ParagraphStyle(
            'Date',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.gray,
            alignment=1
        )
        from datetime import datetime
        elements.append(Paragraph(f"Exporté le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", date_style))
        elements.append(Spacer(1, 20))
        
        # Table data
        headers = ["Étiquettes de ligne", "En stock", "Sortie", "Total"]
        table_data = [headers]
        
        for row_data in data:
            table_data.append([
                row_data['type'],
                str(row_data['en_stock']),
                str(row_data['sortie']),
                str(row_data['total'])
            ])
        
        # Create table
        from reportlab.lib.units import inch
        table = Table(table_data, colWidths=[2.5*inch, 1*inch, 1*inch, 1*inch], repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        elements.append(table)
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="situation_stock.pdf"'
        return response
