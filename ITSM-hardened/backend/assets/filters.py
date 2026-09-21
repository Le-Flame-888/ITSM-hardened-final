import django_filters
from assets.models import Actif, Attribution, Licence

class ActifFilter(django_filters.FilterSet):
    class Meta:
        model = Actif
        fields = {
            'type': ['exact'],
            'statut': ['exact'],
            'direction': ['exact'],
            'date_achat': ['exact', 'gte', 'lte'],
        }


class AttributionFilter(django_filters.FilterSet):
    en_cours = django_filters.BooleanFilter(method='filter_en_cours', label="Attribution en cours")

    class Meta:
        model = Attribution
        fields = {
            'actif': ['exact'],
            'user': ['exact'],
            'actif__direction': ['exact'],
            'date_debut': ['exact', 'gte', 'lte'],
        }

    def filter_en_cours(self, queryset, name, value):
        if value is True:
            return queryset.filter(date_fin__isnull=True)
        elif value is False:
            return queryset.filter(date_fin__isnull=False)
        return queryset


class LicenceFilter(django_filters.FilterSet):
    expiration_proche = django_filters.BooleanFilter(method='filter_expiration_proche', label="Expiration dans moins de 30 jours")

    class Meta:
        model = Licence
        fields = {
            'actif': ['exact'],
            'nom_logiciel': ['icontains'],
            'editeur': ['icontains'],
        }

    def filter_expiration_proche(self, queryset, name, value):
        from django.utils import timezone
        from datetime import timedelta
        if value:
            trente_jours_plus_tard = timezone.now().date() + timedelta(days=30)
            return queryset.filter(
                date_expiration__gte=timezone.now().date(),
                date_expiration__lte=trente_jours_plus_tard
            )
        return queryset
