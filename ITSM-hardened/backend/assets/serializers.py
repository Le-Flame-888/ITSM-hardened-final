import os
import zipfile

from rest_framework import serializers
from assets.models import Actif, Attribution, Licence
from organizations.serializers import DirectionSerializer
from authentication.serializers import UserSerializer
from assets.models import Actif, Attribution, Licence, Fournisseur, PieceJointe
from config.utils import sanitize_string, validate_sql_injection, validate_path_traversal
from assets.access import assert_direction_access
import logging

logger = logging.getLogger('sigai.audit')

class FournisseurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fournisseur
        fields = '__all__'

class ActifSerializer(serializers.ModelSerializer):
    direction_detail = DirectionSerializer(source='direction', read_only=True)
    created_by_detail = UserSerializer(source='created_by', read_only=True)
    fournisseur_detail = FournisseurSerializer(source='fournisseur', read_only=True)
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = Actif
        fields = [
            'id', 'asset_tag', 'designation', 'type', 'type_display', 'marque', 'modele', 
            'numero_serie', 'numero_inventaire', 'statut', 'statut_display', 'date_achat', 
            'fin_garantie', 'localisation', 'direction', 'direction_detail', 
            'affectation_1', 'affectation_2', 'affectation_3', 'entite', 'origine',
            'fournisseur', 'fournisseur_detail', 'marche_bc',
            'notes', 'created_by', 'created_by_detail', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']

    def validate_marque(self, value):
        if validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in marque: {value}")
            raise serializers.ValidationError("Données invalides")
        return sanitize_string(value, max_length=100)
    
    def validate_modele(self, value):
        if validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in modele: {value}")
            raise serializers.ValidationError("Données invalides")
        return sanitize_string(value, max_length=100)
    
    def validate_numero_serie(self, value):
        if validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in numero_serie: {value}")
            raise serializers.ValidationError("Données invalides")
        return sanitize_string(value, max_length=150)
    
    def validate_localisation(self, value):
        if value and validate_path_traversal(value):
            logger.warning(f"Path traversal attempt in localisation: {value}")
            raise serializers.ValidationError("Données invalides")
        if value and validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in localisation: {value}")
            raise serializers.ValidationError("Données invalides")
        return sanitize_string(value, max_length=255) if value else value
    
    def validate_notes(self, value):
        if value and validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in notes: {value}")
            raise serializers.ValidationError("Données invalides")
        return sanitize_string(value, max_length=5000) if value else value

    def validate(self, attrs):
        request = self.context.get('request')
        direction = attrs.get('direction') or getattr(self.instance, 'direction', None)
        if request:
            assert_direction_access(request.user, getattr(direction, 'id', None))
        return super().validate(attrs)


class AttributionSerializer(serializers.ModelSerializer):
    actif_detail = ActifSerializer(source='actif', read_only=True)
    user_detail = UserSerializer(source='user', read_only=True)
    created_by_detail = UserSerializer(source='created_by', read_only=True)

    class Meta:
        model = Attribution
        fields = [
            'id', 'actif', 'actif_detail', 'user', 'user_detail', 
            'date_debut', 'date_fin', 'notes', 'created_by', 
            'created_by_detail', 'created_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at']

    def validate_notes(self, value):
        if value and validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in attribution notes: {value}")
            raise serializers.ValidationError("Données invalides")
        return sanitize_string(value, max_length=5000) if value else value

    def validate(self, attrs):
        # Enforce validation in serializer too
        actif = attrs.get('actif')
        date_debut = attrs.get('date_debut')
        date_fin = attrs.get('date_fin')

        if date_debut and date_fin and date_debut > date_fin:
            raise serializers.ValidationError({
                'date_fin': "La date de fin ne peut pas être antérieure à la date de début."
            })

        if actif and actif.statut == Actif.Statut.REFORME:
            raise serializers.ValidationError({
                'actif': "Impossible d'attribuer un actif réformé."
            })

        request = self.context.get('request')
        if request:
            effective_actif = actif or getattr(self.instance, 'actif', None)
            target_user = attrs.get('user') or getattr(self.instance, 'user', None)
            assert_direction_access(
                request.user,
                getattr(effective_actif, 'direction_id', None),
            )
            assert_direction_access(
                request.user,
                getattr(target_user, 'direction_id', None),
            )

        return attrs


class LicenceSerializer(serializers.ModelSerializer):
    actif_detail = ActifSerializer(source='actif', read_only=True)

    class Meta:
        model = Licence
        fields = [
            'id', 'nom_logiciel', 'editeur', 'nb_postes', 
            'date_expiration', 'cle_licence', 'actif', 'actif_detail', 
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def validate_nom_logiciel(self, value):
        if validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in nom_logiciel: {value}")
            raise serializers.ValidationError("Données invalides")
        return sanitize_string(value, max_length=150)
    
    def validate_editeur(self, value):
        if validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in editeur: {value}")
            raise serializers.ValidationError("Données invalides")
        return sanitize_string(value, max_length=100)

    def validate(self, attrs):
        request = self.context.get('request')
        if request:
            actif = attrs.get('actif') or getattr(self.instance, 'actif', None)
            assert_direction_access(
                request.user,
                getattr(actif, 'direction_id', None),
            )
        return super().validate(attrs)


class PieceJointeSerializer(serializers.ModelSerializer):
    MAX_FILE_SIZE = 10 * 1024 * 1024
    ALLOWED_TYPES = {
        '.pdf': {'application/pdf'},
        '.png': {'image/png'},
        '.jpg': {'image/jpeg'},
        '.jpeg': {'image/jpeg'},
        '.txt': {'text/plain'},
        '.docx': {
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        },
        '.xlsx': {
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        },
    }

    # The raw storage path is intentionally not exposed for reading: nothing
    # should serve MEDIA_ROOT directly (that would bypass per-direction
    # authorization). Clients must fetch the file through the authenticated
    # `download` action, which enforces the same access control as every
    # other endpoint on this viewset.
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = PieceJointe
        fields = [
            'id', 'fichier', 'download_url', 'nom_original', 'type_mime', 'taille',
            'actif', 'ticket', 'uploade_par', 'date_upload'
        ]
        read_only_fields = ['id', 'nom_original', 'type_mime', 'taille', 'uploade_par', 'date_upload']
        extra_kwargs = {'fichier': {'write_only': True}}

    def get_download_url(self, obj):
        from django.urls import reverse
        request = self.context.get('request')
        try:
            url = reverse('piece-jointe-download', kwargs={'pk': obj.pk})
        except Exception:
            return None
        return request.build_absolute_uri(url) if request else url

    def validate_fichier(self, value):
        if value.size > self.MAX_FILE_SIZE:
            raise serializers.ValidationError(
                "Le fichier dépasse la taille maximale de 10 Mo."
            )

        filename = os.path.basename(value.name)
        extension = os.path.splitext(filename)[1].lower()
        content_type = (getattr(value, 'content_type', '') or '').lower()
        allowed_mimes = self.ALLOWED_TYPES.get(extension)
        if not allowed_mimes or content_type not in allowed_mimes:
            raise serializers.ValidationError("Type de fichier non autorisé.")

        header = value.read(8)
        value.seek(0)
        signatures = {
            '.pdf': (b'%PDF-',),
            '.png': (b'\x89PNG\r\n\x1a\n',),
            '.jpg': (b'\xff\xd8\xff',),
            '.jpeg': (b'\xff\xd8\xff',),
            '.docx': (b'PK\x03\x04',),
            '.xlsx': (b'PK\x03\x04',),
        }
        if extension in signatures and not header.startswith(signatures[extension]):
            raise serializers.ValidationError(
                "Le contenu du fichier ne correspond pas à son extension."
            )

        if extension in {'.docx', '.xlsx'}:
            try:
                with zipfile.ZipFile(value) as archive:
                    names = set(archive.namelist())
                    expected_prefix = 'word/' if extension == '.docx' else 'xl/'
                    if (
                        '[Content_Types].xml' not in names
                        or not any(name.startswith(expected_prefix) for name in names)
                    ):
                        raise serializers.ValidationError(
                            "Structure de document Office invalide."
                        )
            except (zipfile.BadZipFile, OSError):
                raise serializers.ValidationError("Document Office invalide.")
            finally:
                value.seek(0)

        if extension == '.txt':
            sample = value.read(min(value.size, 65536))
            value.seek(0)
            if b'\x00' in sample:
                raise serializers.ValidationError("Fichier texte invalide.")

        value.name = filename
        return value

    def validate(self, attrs):
        actif = attrs.get('actif') or getattr(self.instance, 'actif', None)
        ticket = attrs.get('ticket') or getattr(self.instance, 'ticket', None)
        if bool(actif) == bool(ticket):
            raise serializers.ValidationError(
                "La pièce jointe doit être liée à un actif ou à un ticket, exclusivement."
            )

        request = self.context.get('request')
        if request:
            direction_id = (
                getattr(actif, 'direction_id', None)
                if actif
                else getattr(getattr(ticket, 'actif', None), 'direction_id', None)
            )
            assert_direction_access(request.user, direction_id)
        return super().validate(attrs)
