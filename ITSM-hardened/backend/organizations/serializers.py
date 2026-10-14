import unicodedata
from rest_framework import serializers
from organizations.models import Direction
from organizations.normalization import normalize_direction_name

class DirectionSerializer(serializers.ModelSerializer):
    def validate_nom(self, value):
        value = ' '.join(unicodedata.normalize('NFKC', value).split())
        normalized = normalize_direction_name(value)
        if not normalized:
            raise serializers.ValidationError("Le nom est obligatoire.")
        if len(value) > 150:
            raise serializers.ValidationError("Le nom ne peut pas dépasser 150 caractères.")
        matches = Direction.objects.filter(nom_normalise=normalized)
        if self.instance:
            matches = matches.exclude(pk=self.instance.pk)
        if matches.exists():
            raise serializers.ValidationError("Une direction porte déjà ce nom.")
        return value

    def validate_responsable(self, value):
        return ' '.join(value.split()) if value else ''

    class Meta:
        model = Direction
        fields = ['id', 'nom', 'responsable', 'created_at']
        read_only_fields = ['id', 'created_at']
