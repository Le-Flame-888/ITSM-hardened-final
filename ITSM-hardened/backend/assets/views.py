import csv
import io
from django.http import HttpResponse, FileResponse, Http404
from django.utils import timezone
from rest_framework import viewsets, status, permissions, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.exceptions import ValidationError as DjangoValidationError

# ReportLab imports for PDF export
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# Openpyxl imports for Excel export
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

from assets.models import Actif, Attribution, Licence, PieceJointe
from assets.serializers import ActifSerializer, AttributionSerializer, LicenceSerializer, PieceJointeSerializer
from assets.filters import ActifFilter, AttributionFilter, LicenceFilter
from assets.services import assign_asset_to_user, close_attribution, reform_asset
from authentication.permissions import RoleBasedPermission, IsSuperAdmin, IsAuditor
from assets.access import (
    scope_assets,
    scope_attributions,
    scope_licences,
    scope_attachments,
)


class ActifViewSet(viewsets.ModelViewSet):
    queryset = Actif.objects.all()
    serializer_class = ActifSerializer
    permission_classes = [permissions.IsAuthenticated, RoleBasedPermission]
    filterset_class = ActifFilter
    search_fields = ['numero_serie', 'marque', 'modele', 'localisation']
    ordering_fields = ['created_at', 'date_achat', 'fin_garantie']

    def get_queryset(self):
        return scope_assets(
            Actif.objects.select_related('direction', 'fournisseur', 'created_by'),
            self.request.user,
        )

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated, IsSuperAdmin])
    def reformer(self, request, pk=None):
        actif = self.get_object()
        notes = request.data.get('notes', '')
        try:
            reform_asset(actif, notes=notes, user=request.user)
            return Response({"success": f"L'actif {actif.numero_serie} a été mis en réforme avec succès."}, status=status.HTTP_200_OK)
        except DjangoValidationError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def export_pdf(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(letter), rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        elements = []

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=18,
            spaceAfter=15,
            textColor=colors.HexColor('#0F172A')
        )
        
        elements.append(Paragraph("SIGAI — Liste des Actifs Informatiques", title_style))
        elements.append(Spacer(1, 10))

        # Table data
        data = [["Type", "Marque", "Modèle", "N° Série", "Statut", "Direction", "Date d'achat"]]
        for actif in queryset:
            data.append([
                actif.get_type_display(),
                actif.marque,
                actif.modele,
                actif.numero_serie,
                actif.get_statut_display(),
                actif.direction.nom,
                actif.date_achat.strftime('%d/%m/%Y') if actif.date_achat else ''
            ])

        # Style table
        t = Table(data)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 10),
            ('BOTTOMPADDING', (0,0), (-1,0), 8),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#F8FAFC')),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#E2E8F0')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F1F5F9')]),
            ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
            ('FONTSIZE', (0,1), (-1,-1), 9),
        ]))
        
        elements.append(t)
        doc.build(elements)

        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="actifs_export.pdf"'
        return response

    @action(detail=False, methods=['get'])
    def export_xlsx(self, request):
        queryset = self.filter_queryset(self.get_queryset())

        # Create Excel workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Actifs Informatiques"

        # Headers
        headers = [
            "Type", "Marque", "Modèle", "N° Série", "N° Inventaire", "Statut",
            "Direction", "Affectation 1", "Affectation 2", "Affectation 3",
            "Entité", "Origine", "Société/Fournisseur", "Marché/BC",
            "Localisation", "Date d'achat", "Fin garantie"
        ]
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
        for actif in queryset:
            ws.append([
                actif.get_type_display(),
                actif.marque,
                actif.modele,
                actif.numero_serie,
                actif.numero_inventaire or '',
                actif.get_statut_display(),
                actif.direction.nom if actif.direction else '',
                actif.affectation_1 or '',
                actif.affectation_2 or '',
                actif.affectation_3 or '',
                actif.entite or '',
                actif.origine or '',
                actif.fournisseur.nom if actif.fournisseur else '',
                actif.marche_bc or '',
                actif.localisation or '',
                actif.date_achat.strftime('%Y-%m-%d') if actif.date_achat else '',
                actif.fin_garantie.strftime('%Y-%m-%d') if actif.fin_garantie else ''
            ])

        # Adjust column widths
        for col in ws.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

        # Save to virtual file
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        response = HttpResponse(buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="actifs_export.xlsx"'
        return response

    @action(detail=False, methods=['get'])
    def export_pdf(self, request):
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        if request.method == 'OPTIONS':
            response = HttpResponse()
            response['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
            response['Access-Control-Allow-Headers'] = 'content-type, authorization'
            return response

        queryset = self.filter_queryset(self.get_queryset())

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
        elements.append(Paragraph("Rapport des Actifs Informatiques", title_style))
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
        headers = [
            "Type", "Marque", "Modèle", "N° Série", "N° INV", "Statut",
            "Direction", "Affectation 1", "Affectation 2", "Affectation 3",
            "Entité", "Origine", "Fournisseur", "Marché/BC",
            "Localisation", "Date Achat", "Fin Garantie"
        ]

        data = [headers]
        for actif in queryset:
            data.append([
                actif.get_type_display(),
                actif.marque,
                actif.modele,
                actif.numero_serie,
                actif.numero_inventaire or '-',
                actif.get_statut_display(),
                actif.direction.nom if actif.direction else '-',
                actif.affectation_1 or '-',
                actif.affectation_2 or '-',
                actif.affectation_3 or '-',
                actif.entite or '-',
                actif.origine or '-',
                actif.fournisseur.nom if actif.fournisseur else '-',
                actif.marche_bc or '-',
                actif.localisation or '-',
                actif.date_achat.strftime('%d/%m/%Y') if actif.date_achat else '-',
                actif.fin_garantie.strftime('%d/%m/%Y') if actif.fin_garantie else '-'
            ])

        # Create table
        table = Table(data, colWidths=[0.8*inch]*17, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        elements.append(table)

        # Build PDF
        doc.build(elements)
        buffer.seek(0)

        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="actifs_export.pdf"'
        return response

    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated, IsSuperAdmin])
    def import_csv(self, request):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({"error": "Aucun fichier fourni."}, status=status.HTTP_400_BAD_REQUEST)

        # Basic mime check
        if not (file_obj.name.endswith('.csv') or file_obj.name.endswith('.xlsx')):
            return Response({"error": "Format invalide. CSV ou XLSX uniquement."}, status=status.HTTP_400_BAD_REQUEST)

        from organizations.models import Direction
        from assets.models import Fournisseur
        created_count = 0
        errors = []

        def get_val(row_dict, *keys):
            for k in keys:
                for rk, rv in row_dict.items():
                    if str(rk).strip().lower() == str(k).strip().lower():
                        return rv
            return ''

        if file_obj.name.endswith('.csv'):
            data_file = io.TextIOWrapper(file_obj, encoding='utf-8')
            reader = csv.DictReader(data_file)
            for idx, row in enumerate(reader):
                try:
                    dir_name = get_val(row, 'direction', 'direction')
                    direction = Direction.objects.filter(nom__iexact=dir_name).first() if dir_name else None
                    if not direction and dir_name:
                        direction = Direction.objects.create(nom=dir_name)
                    
                    fournisseur_name = get_val(row, 'fournisseur', 'société', 'societe')
                    fournisseur = Fournisseur.objects.filter(nom__iexact=fournisseur_name).first() if fournisseur_name else None
                    if not fournisseur and fournisseur_name:
                        fournisseur = Fournisseur.objects.create(nom=fournisseur_name)

                    notes = str(get_val(row, 'notes', 'observation', 'observations'))
                    flag = str(get_val(row, 'flag'))
                    if flag:
                        notes = f"[Flag: {flag}] " + notes

                    Actif.objects.create(
                        designation=get_val(row, 'designation', 'désignation'),
                        type=get_val(row, 'type', 'PC') or 'PC',
                        marque=get_val(row, 'marque') or 'Inconnue',
                        modele=get_val(row, 'modele', 'modèle') or 'Inconnu',
                        numero_serie=get_val(row, 'numero_serie', 's/n', 'sn'),
                        numero_inventaire=get_val(row, 'numero_inventaire', 'n° inv', 'n inv', 'inv'),
                        statut=get_val(row, 'statut', 'en_stock') or 'en_stock',
                        date_achat=get_val(row, 'date_achat') or None,
                        fin_garantie=get_val(row, 'fin_garantie') or None,
                        localisation=get_val(row, 'localisation', 'local'),
                        direction=direction,
                        affectation_1=get_val(row, 'affectation_1', 'affectation 1'),
                        affectation_2=get_val(row, 'affectation_2', 'affectation 2'),
                        affectation_3=get_val(row, 'affectation_3', 'affectation 3'),
                        entite=get_val(row, 'entite', 'entité'),
                        origine=get_val(row, 'origine'),
                        fournisseur=fournisseur,
                        marche_bc=get_val(row, 'marche_bc', 'marché/bc', 'marche/bc', 'bc'),
                        notes=notes,
                        created_by=request.user
                    )
                    created_count += 1
                except Exception as e:
                    errors.append(f"Ligne {idx+2}: {str(e)}")

        else: # XLSX
            try:
                wb = openpyxl.load_workbook(file_obj)
                ws = wb.active
                headers = [cell.value for cell in ws[1]]
                for row_idx in range(2, ws.max_row + 1):
                    row_data = {}
                    for col_idx, header in enumerate(headers):
                        if header:
                            row_data[header] = ws.cell(row=row_idx, column=col_idx+1).value

                    try:
                        dir_name = get_val(row_data, 'direction', 'direction')
                        direction = Direction.objects.filter(nom__iexact=dir_name).first() if dir_name else None
                        if not direction and dir_name:
                            direction = Direction.objects.create(nom=dir_name)

                        fournisseur_name = get_val(row_data, 'fournisseur', 'société', 'societe', 'société/fournisseur')
                        fournisseur = Fournisseur.objects.filter(nom__iexact=fournisseur_name).first() if fournisseur_name else None
                        if not fournisseur and fournisseur_name:
                            fournisseur = Fournisseur.objects.create(nom=fournisseur_name)

                        notes = str(get_val(row_data, 'notes', 'observation', 'observations') or '')
                        flag = str(get_val(row_data, 'flag') or '')
                        if flag:
                            notes = f"[Flag: {flag}] " + notes

                        # Get serial number to check if asset exists
                        numero_serie = get_val(row_data, 'numero_serie', 's/n', 'sn', 'n° série')
                        numero_inventaire = get_val(row_data, 'numero_inventaire', 'n° inventaire', 'n° inv', 'n inv', 'inv')

                        # Check if asset exists by serial number or inventory number
                        existing_actif = None
                        if numero_serie:
                            existing_actif = Actif.objects.filter(numero_serie__iexact=str(numero_serie)).first()
                        elif numero_inventaire:
                            existing_actif = Actif.objects.filter(numero_inventaire__iexact=str(numero_inventaire)).first()

                        # Map export field names to model fields
                        type_val = get_val(row_data, 'type', 'type')
                        statut_val = get_val(row_data, 'statut', 'statut')

                        # Convert display values to enum values
                        type_mapping = {
                            'Ordinateur': 'PC',
                            'Serveur': 'serveur',
                            'Imprimante': 'imprimante',
                            'Scanner': 'scanner',
                            'Routeur': 'routeur',
                            'Switch': 'switch',
                            'Autre': 'autre'
                        }
                        statut_mapping = {
                            'En stock': 'en_stock',
                            'Attribué': 'attribue',
                            'En panne': 'en_panne',
                            'En réparation': 'en_reparation',
                            'Hors service': 'hors_service',
                            'Réformé': 'reforme',
                            'Perdu': 'perdu',
                            'Volé': 'vole'
                        }

                        type_enum = type_mapping.get(type_val, type_val) if type_val else 'PC'
                        statut_enum = statut_mapping.get(statut_val, statut_val) if statut_val else 'en_stock'

                        if existing_actif:
                            # Update existing asset
                            existing_actif.marque = get_val(row_data, 'marque') or existing_actif.marque
                            existing_actif.modele = get_val(row_data, 'modele', 'modèle') or existing_actif.modele
                            existing_actif.numero_inventaire = numero_inventaire or existing_actif.numero_inventaire
                            existing_actif.type = type_enum
                            existing_actif.statut = statut_enum
                            existing_actif.date_achat = get_val(row_data, 'date d\'achat', 'date_achat') or existing_actif.date_achat
                            existing_actif.fin_garantie = get_val(row_data, 'fin garantie', 'fin_garantie') or existing_actif.fin_garantie
                            existing_actif.localisation = get_val(row_data, 'localisation', 'local') or existing_actif.localisation
                            existing_actif.direction = direction or existing_actif.direction
                            existing_actif.affectation_1 = get_val(row_data, 'affectation 1', 'affectation_1') or existing_actif.affectation_1
                            existing_actif.affectation_2 = get_val(row_data, 'affectation 2', 'affectation_2') or existing_actif.affectation_2
                            existing_actif.affectation_3 = get_val(row_data, 'affectation 3', 'affectation_3') or existing_actif.affectation_3
                            existing_actif.entite = get_val(row_data, 'entité', 'entite') or existing_actif.entite
                            existing_actif.origine = get_val(row_data, 'origine') or existing_actif.origine
                            existing_actif.fournisseur = fournisseur or existing_actif.fournisseur
                            existing_actif.marche_bc = get_val(row_data, 'marché/bc', 'marche_bc', 'marche/bc', 'bc') or existing_actif.marche_bc
                            existing_actif.notes = notes or existing_actif.notes
                            existing_actif.save()
                            created_count += 1
                        else:
                            # Create new asset
                            Actif.objects.create(
                                designation=get_val(row_data, 'designation', 'désignation'),
                                type=type_enum,
                                marque=get_val(row_data, 'marque') or 'Inconnue',
                                modele=get_val(row_data, 'modele', 'modèle') or 'Inconnu',
                                numero_serie=numero_serie,
                                numero_inventaire=numero_inventaire,
                                statut=statut_enum,
                                date_achat=get_val(row_data, 'date d\'achat', 'date_achat') or None,
                                fin_garantie=get_val(row_data, 'fin garantie', 'fin_garantie') or None,
                                localisation=get_val(row_data, 'localisation', 'local'),
                                direction=direction,
                                affectation_1=get_val(row_data, 'affectation 1', 'affectation_1'),
                                affectation_2=get_val(row_data, 'affectation 2', 'affectation_2'),
                                affectation_3=get_val(row_data, 'affectation 3', 'affectation_3'),
                                entite=get_val(row_data, 'entité', 'entite'),
                                origine=get_val(row_data, 'origine'),
                                fournisseur=fournisseur,
                                marche_bc=get_val(row_data, 'marché/bc', 'marche_bc', 'marche/bc', 'bc'),
                                notes=notes,
                                created_by=request.user
                            )
                            created_count += 1
                    except Exception as e:
                        errors.append(f"Ligne {row_idx}: {str(e)}")
            except Exception as e:
                return Response({"error": f"Erreur de lecture du fichier Excel: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "success": f"{created_count} actifs importés avec succès.",
            "errors": errors
        }, status=status.HTTP_200_OK if not errors else status.HTTP_207_MULTI_STATUS)


class AttributionViewSet(viewsets.ModelViewSet):
    queryset = Attribution.objects.all()
    serializer_class = AttributionSerializer
    permission_classes = [permissions.IsAuthenticated, RoleBasedPermission]
    filterset_class = AttributionFilter
    search_fields = ['actif__numero_serie', 'actif__marque', 'user__nom', 'user__prenom']

    def get_queryset(self):
        return scope_attributions(
            Attribution.objects.select_related('actif__direction', 'user', 'created_by'),
            self.request.user,
        )

    def perform_create(self, serializer):
        # We invoke our business service instead of simple serializer save
        # to ensure the state transition (actif to attribue) is handled
        actif = serializer.validated_data['actif']
        user = serializer.validated_data['user']
        date_debut = serializer.validated_data['date_debut']
        notes = serializer.validated_data.get('notes', '')
        
        try:
            attribution = assign_asset_to_user(
                actif=actif,
                user=user,
                date_debut=date_debut,
                notes=notes,
                created_by=self.request.user
            )
            serializer.instance = attribution
        except DjangoValidationError as e:
            raise serializers.ValidationError(str(e))

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated, IsSuperAdmin])
    def cloturer(self, request, pk=None):
        attribution = self.get_object()
        date_fin = request.data.get('date_fin')
        if date_fin is not None:
            date_fin = serializers.DateField().run_validation(date_fin)
        
        try:
            close_attribution(attribution, date_fin=date_fin)
            return Response({"success": f"L'attribution a été clôturée avec succès."}, status=status.HTTP_200_OK)
        except DjangoValidationError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class LicenceViewSet(viewsets.ModelViewSet):
    queryset = Licence.objects.all()
    serializer_class = LicenceSerializer
    permission_classes = [permissions.IsAuthenticated, RoleBasedPermission]
    filterset_class = LicenceFilter
    search_fields = ['nom_logiciel', 'editeur', 'cle_licence']
    ordering_fields = ['date_expiration', 'created_at']

    def get_queryset(self):
        return scope_licences(
            Licence.objects.select_related('actif__direction'),
            self.request.user,
        )


class PieceJointeViewSet(viewsets.ModelViewSet):
    queryset = PieceJointe.objects.all()
    serializer_class = PieceJointeSerializer
    permission_classes = [permissions.IsAuthenticated, RoleBasedPermission]

    def get_queryset(self):
        return scope_attachments(
            PieceJointe.objects.select_related(
                'actif__direction',
                'ticket__actif__direction',
                'uploade_par',
            ),
            self.request.user,
        )

    def perform_create(self, serializer):
        file_obj = self.request.FILES.get('fichier')
        if file_obj:
            serializer.save(
                uploade_par=self.request.user,
                nom_original=file_obj.name,
                taille=file_obj.size,
                type_mime=file_obj.content_type or 'application/octet-stream'
            )
        else:
            serializer.save(uploade_par=self.request.user)

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """
        Authenticated, authorized attachment download.

        MEDIA_ROOT must NEVER be exposed directly by the reverse proxy —
        this is the only sanctioned way to fetch an attachment. Reusing
        get_queryset() means the same per-direction scoping
        (scope_attachments) and RBAC (RoleBasedPermission) that gate every
        other action on this viewset also gate downloads, so a user cannot
        obtain a file belonging to an asset/ticket outside their direction
        even if they know or guess its ID.
        """
        piece = self.get_object()
        if not piece.fichier:
            raise Http404
        try:
            file_handle = piece.fichier.open('rb')
        except (FileNotFoundError, OSError):
            raise Http404

        response = FileResponse(
            file_handle,
            content_type=piece.type_mime or 'application/octet-stream',
        )
        # attachment (not inline): prevents the browser from rendering an
        # uploaded HTML/SVG-like file in the app's own origin.
        safe_name = piece.nom_original.replace('"', '').replace('\r', '').replace('\n', '')
        response['Content-Disposition'] = f'attachment; filename="{safe_name}"'
        response['X-Content-Type-Options'] = 'nosniff'
        return response
