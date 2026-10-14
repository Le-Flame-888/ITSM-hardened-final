from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from rest_framework.exceptions import ValidationError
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

    def _save_direction(self, serializer):
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError as error:
            # A competing request may insert the same key after validation.
            from organizations.normalization import normalize_direction_name
            matches = Direction.objects.filter(nom_normalise=normalize_direction_name(serializer.validated_data.get('nom', serializer.instance.nom if serializer.instance else '')))
            if serializer.instance:
                matches = matches.exclude(pk=serializer.instance.pk)
            if matches.exists():
                raise ValidationError({'nom': ['Une direction porte déjà ce nom.']}) from error
            raise

    def perform_create(self, serializer):
        self._save_direction(serializer)

    def perform_update(self, serializer):
        self._save_direction(serializer)

    def perform_destroy(self, instance):
        with transaction.atomic():
            instance = Direction.objects.select_for_update().get(pk=instance.pk)
            # Include every reverse relation, including assets, users and future records.
            for relation in instance._meta.related_objects:
                if getattr(instance, relation.get_accessor_name()).exists():
                    raise ValidationError({"detail": "Impossible de supprimer cette direction : des utilisateurs, actifs ou autres dossiers y sont rattachés."})
            try:
                instance.delete()
            except ProtectedError:
                raise ValidationError({"detail": "Cette direction est utilisée par d’autres dossiers."})
