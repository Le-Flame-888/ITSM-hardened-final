from django.contrib import admin
from .models import (
    Actif, Attribution, Licence, CategorieActif, Fournisseur, 
    Contrat, Localisation, TicketMaintenance, PieceJointe, 
    DemandeBesoin, HistoriqueStatutActif
)


@admin.register(Actif)
class ActifAdmin(admin.ModelAdmin):
    list_display = ['asset_tag', 'designation', 'type', 'marque', 'modele', 'statut', 'direction']
    list_filter = ['type', 'statut', 'direction']
    search_fields = ['asset_tag', 'designation', 'marque', 'modele', 'numero_serie']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Attribution)
class AttributionAdmin(admin.ModelAdmin):
    list_display = ['actif', 'user', 'date_debut', 'date_fin']
    list_filter = ['date_debut', 'date_fin']
    search_fields = ['actif__designation', 'user__email', 'user__nom', 'user__prenom']
    readonly_fields = ['created_at']


@admin.register(Licence)
class LicenceAdmin(admin.ModelAdmin):
    list_display = ['nom_logiciel', 'editeur', 'nb_postes', 'date_expiration']
    list_filter = ['date_expiration']
    search_fields = ['nom_logiciel', 'editeur']
    readonly_fields = ['created_at']


@admin.register(CategorieActif)
class CategorieActifAdmin(admin.ModelAdmin):
    list_display = ['nom', 'created_at']
    search_fields = ['nom']
    readonly_fields = ['created_at']


@admin.register(Fournisseur)
class FournisseurAdmin(admin.ModelAdmin):
    list_display = ['nom', 'contact', 'email', 'telephone']
    search_fields = ['nom', 'email', 'contact']
    readonly_fields = ['created_at']


@admin.register(Contrat)
class ContratAdmin(admin.ModelAdmin):
    list_display = ['numero_contrat', 'fournisseur', 'type_contrat', 'date_debut', 'date_fin']
    list_filter = ['date_debut', 'date_fin', 'type_contrat']
    search_fields = ['numero_contrat', 'fournisseur__nom']
    readonly_fields = ['created_at']


@admin.register(Localisation)
class LocalisationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'batiment', 'etage', 'bureau', 'direction']
    list_filter = ['direction']
    search_fields = ['nom', 'batiment']
    readonly_fields = ['created_at']


@admin.register(TicketMaintenance)
class TicketMaintenanceAdmin(admin.ModelAdmin):
    list_display = ['numero_ticket', 'actif', 'titre', 'statut', 'priorite', 'assigne_a', 'date_ouverture']
    list_filter = ['statut', 'priorite', 'date_ouverture']
    search_fields = ['numero_ticket', 'titre', 'actif__designation']
    readonly_fields = ['date_ouverture', 'date_resolution']


@admin.register(PieceJointe)
class PieceJointeAdmin(admin.ModelAdmin):
    list_display = ['nom_original', 'type_mime', 'taille', 'actif', 'ticket', 'date_upload']
    list_filter = ['date_upload']
    search_fields = ['nom_original']
    readonly_fields = ['date_upload']


@admin.register(DemandeBesoin)
class DemandeBesoinAdmin(admin.ModelAdmin):
    list_display = ['numero_demande', 'type_actif_demande', 'quantite', 'statut', 'demandeur', 'direction', 'date_demande']
    list_filter = ['statut', 'date_demande']
    search_fields = ['numero_demande', 'type_actif_demande']
    readonly_fields = ['date_demande', 'date_traitement']


@admin.register(HistoriqueStatutActif)
class HistoriqueStatutActifAdmin(admin.ModelAdmin):
    list_display = ['actif', 'ancien_statut', 'nouveau_statut', 'change_par', 'date_changement']
    list_filter = ['date_changement', 'nouveau_statut']
    search_fields = ['actif__designation']
    readonly_fields = ['date_changement']
