from django.utils import timezone
from django.core.exceptions import ValidationError
from assets.models import Actif, Attribution

def assign_asset_to_user(actif, user, date_debut, notes=None, created_by=None):
    """
    Business service to assign an asset to a user.
    """
    if actif.statut == Actif.Statut.REFORME:
        raise ValidationError("Un actif réformé ne peut pas être attribué.")

    # Close any existing active attributions for this asset first
    active_attributions = Attribution.objects.filter(actif=actif, date_fin__isnull=True)
    for attr in active_attributions:
        attr.date_fin = date_debut
        attr.save()

    # Create the new attribution
    attribution = Attribution.objects.create(
        actif=actif,
        user=user,
        date_debut=date_debut,
        notes=notes,
        created_by=created_by
    )

    # Update asset status
    actif.statut = Actif.Statut.ATTRIBUE
    actif.save()

    return attribution


def close_attribution(attribution, date_fin=None):
    """
    Business service to close an attribution and return the asset to stock.
    """
    if attribution.date_fin is not None:
        raise ValidationError("Cette attribution est déjà clôturée.")

    end_date = date_fin or timezone.now().date()
    if end_date < attribution.date_debut:
        raise ValidationError("La date de fin ne peut pas être antérieure à la date de début.")

    attribution.date_fin = end_date
    attribution.save()

    # Update asset status back to stock (if not reformed or in panne/reparation)
    actif = attribution.actif
    if actif.statut == Actif.Statut.ATTRIBUE:
        actif.statut = Actif.Statut.EN_STOCK
        actif.save()


def reform_asset(actif, notes=None, user=None):
    """
    Business service to reform an asset. Permanent state.
    Closes active attributions.
    """
    if actif.statut == Actif.Statut.REFORME:
        raise ValidationError("Cet actif est déjà réformé.")

    # Close active attributions
    active_attributions = Attribution.objects.filter(actif=actif, date_fin__isnull=True)
    today = timezone.now().date()
    for attr in active_attributions:
        attr.date_fin = today
        attr.notes = (attr.notes or "") + f"\n[Clôturé automatiquement suite à la mise en réforme de l'actif le {today}]"
        attr.save()

    # Set to reformed
    actif.statut = Actif.Statut.REFORME
    if notes:
        actif.notes = (actif.notes or "") + f"\n[Réforme] {notes}"
    actif.save()
