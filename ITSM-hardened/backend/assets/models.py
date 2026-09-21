import uuid
import base64
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from cryptography.fernet import Fernet

# Helper for encryption using separate FERNET_KEY
def get_fernet():
    # Fernet requires a 32-byte url-safe base64-encoded key
    # Use separate FERNET_KEY from SECRET_KEY as per security requirements
    fernet_key = getattr(settings, 'FERNET_KEY', None)
    if not fernet_key:
        # Fallback to SECRET_KEY if FERNET_KEY not set (not recommended for production)
        key_src = settings.SECRET_KEY.encode()
        if len(key_src) < 32:
            key_src = key_src + b'x' * (32 - len(key_src))
        key_32 = key_src[:32]
        key_b64 = base64.urlsafe_b64encode(key_32)
        return Fernet(key_b64)
    
    # Ensure FERNET_KEY is properly formatted
    if isinstance(fernet_key, str):
        fernet_key = fernet_key.encode()
    if len(fernet_key) < 32:
        fernet_key = fernet_key + b'x' * (32 - len(fernet_key))
    key_32 = fernet_key[:32]
    key_b64 = base64.urlsafe_b64encode(key_32)
    return Fernet(key_b64)

def encrypt_value(value: str) -> str:
    if not value:
        return ""
    fernet = get_fernet()
    return fernet.encrypt(value.encode()).decode()

def decrypt_value(value: str) -> str:
    if not value:
        return ""
    fernet = get_fernet()
    try:
        return fernet.decrypt(value.encode()).decode()
    except Exception:
        return "[Erreur de Déchiffrement]"


class EncryptedCharField(models.TextField):
    """Custom field to store encrypted strings in the database."""
    def get_prep_value(self, value):
        if value is None:
            return None
        return encrypt_value(str(value))

    def from_db_value(self, value, expression, connection):
        if value is None:
            return None
        return decrypt_value(value)

    def to_python(self, value):
        if isinstance(value, str):
            # Checking if it looks like a database encrypted value or plain text.
            # Fernet outputs usually start with gAAAA
            if value.startswith('gAAAA'):
                return decrypt_value(value)
            return value
        return value


class Actif(models.Model):
    class Type(models.TextChoices):
        PC = 'PC', 'Ordinateur'
        SERVEUR = 'serveur', 'Serveur'
        IMPRIMANTE = 'imprimante', 'Imprimante'
        SCANNER = 'scanner', 'Scanner'
        ROUTEUR = 'routeur', 'Routeur'
        SWITCH = 'switch', 'Switch'
        AUTRE = 'autre', 'Autre'

    class Statut(models.TextChoices):
        EN_STOCK = 'en_stock', 'En stock'
        ATTRIBUE = 'attribue', 'Attribué'
        EN_PANNE = 'en_panne', 'En panne'
        EN_REPARATION = 'en_reparation', 'En réparation'
        HORS_SERVICE = 'hors_service', 'Hors service'
        REFORME = 'reforme', 'Réformé'
        PERDU = 'perdu', 'Perdu'
        VOLE = 'vole', 'Volé'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    asset_tag = models.CharField(max_length=50, unique=True, blank=True, null=True, verbose_name="Code d'actif")
    designation = models.CharField(max_length=200, blank=True, null=True, verbose_name="Désignation")
    type = models.CharField(max_length=20, choices=Type.choices, default=Type.PC, verbose_name="Type d'actif")
    marque = models.CharField(max_length=100, verbose_name="Marque")
    modele = models.CharField(max_length=100, verbose_name="Modèle")
    numero_serie = models.CharField(max_length=150, unique=True, verbose_name="Numéro de série")
    numero_inventaire = models.CharField(max_length=100, unique=True, blank=True, null=True, verbose_name="Numéro d'inventaire")
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EN_STOCK, verbose_name="Statut")
    date_achat = models.DateField(verbose_name="Date d'achat")
    fin_garantie = models.DateField(verbose_name="Date de fin de garantie")
    localisation = models.CharField(max_length=255, blank=True, null=True, verbose_name="Localisation")
    direction = models.ForeignKey(
        'organizations.Direction',
        on_delete=models.PROTECT,
        related_name='actifs',
        verbose_name="Direction"
    )
    affectation_1 = models.CharField(max_length=200, blank=True, null=True, verbose_name="Affectation 1")
    affectation_2 = models.CharField(max_length=200, blank=True, null=True, verbose_name="Affectation 2")
    affectation_3 = models.CharField(max_length=200, blank=True, null=True, verbose_name="Affectation 3")
    entite = models.CharField(max_length=200, blank=True, null=True, verbose_name="Entité")
    origine = models.CharField(max_length=100, blank=True, null=True, verbose_name="Origine")
    fournisseur = models.ForeignKey(
        'Fournisseur',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='actifs_fournis',
        verbose_name="Fournisseur (Société)"
    )
    marche_bc = models.CharField(max_length=100, blank=True, null=True, verbose_name="Marché/BC")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='actifs_crees',
        verbose_name="Créé par"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()
        if self.date_achat and self.fin_garantie and self.date_achat > self.fin_garantie:
            raise ValidationError({
                'fin_garantie': "La date de fin de garantie ne peut pas être antérieure à la date d'achat."
            })

    def __str__(self):
        return f"{self.get_type_display()} {self.marque} {self.modele} ({self.numero_serie})"

    class Meta:
        verbose_name = "Actif informatique"
        verbose_name_plural = "Actifs informatiques"
        ordering = ['-created_at']


class Attribution(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actif = models.ForeignKey(Actif, on_delete=models.PROTECT, related_name='attributions', verbose_name="Actif")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='attributions', verbose_name="Bénéficiaire")
    date_debut = models.DateField(default=timezone.now, verbose_name="Date de début")
    date_fin = models.DateField(blank=True, null=True, verbose_name="Date de fin")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='attributions_creees',
        verbose_name="Créé par"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()
        if self.date_debut and self.date_fin and self.date_debut > self.date_fin:
            raise ValidationError({
                'date_fin': "La date de fin ne peut pas être antérieure à la date de début."
            })
        
        # Reformed assets cannot be assigned
        if self.actif and self.actif.statut == Actif.Statut.REFORME:
            raise ValidationError("Impossible d'attribuer un actif réformé.")

    def __str__(self):
        return f"Attribution de {self.actif} à {self.user}"

    class Meta:
        verbose_name = "Attribution"
        verbose_name_plural = "Attributions"
        ordering = ['-date_debut']


class Licence(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom_logiciel = models.CharField(max_length=150, verbose_name="Nom du logiciel")
    editeur = models.CharField(max_length=100, verbose_name="Éditeur")
    nb_postes = models.PositiveIntegerField(default=1, verbose_name="Nombre de postes")
    date_expiration = models.DateField(verbose_name="Date d'expiration")
    cle_licence = EncryptedCharField(verbose_name="Clé de licence")
    actif = models.ForeignKey(
        Actif,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='licences',
        verbose_name="Actif associé"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nom_logiciel} - {self.editeur}"

    class Meta:
        verbose_name = "Licence"
        verbose_name_plural = "Licences"
        ordering = ['-date_expiration']


class CategorieActif(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=100, unique=True, verbose_name="Nom de la catégorie")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = "Catégorie d'actif"
        verbose_name_plural = "Catégories d'actifs"
        ordering = ['nom']


class Fournisseur(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=200, verbose_name="Nom du fournisseur")
    contact = models.CharField(max_length=100, blank=True, null=True, verbose_name="Contact")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")
    telephone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Téléphone")
    adresse = models.TextField(blank=True, null=True, verbose_name="Adresse")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = "Fournisseur"
        verbose_name_plural = "Fournisseurs"
        ordering = ['nom']


class Contrat(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    numero_contrat = models.CharField(max_length=100, unique=True, verbose_name="Numéro de contrat")
    fournisseur = models.ForeignKey(Fournisseur, on_delete=models.PROTECT, related_name='contrats', verbose_name="Fournisseur")
    date_debut = models.DateField(verbose_name="Date de début")
    date_fin = models.DateField(verbose_name="Date de fin")
    type_contrat = models.CharField(max_length=50, verbose_name="Type de contrat")
    montant = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Montant")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.numero_contrat} - {self.fournisseur}"

    class Meta:
        verbose_name = "Contrat"
        verbose_name_plural = "Contrats"
        ordering = ['-date_debut']


class Localisation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=200, verbose_name="Nom de la localisation")
    batiment = models.CharField(max_length=100, blank=True, null=True, verbose_name="Bâtiment")
    etage = models.CharField(max_length=50, blank=True, null=True, verbose_name="Étage")
    bureau = models.CharField(max_length=50, blank=True, null=True, verbose_name="Bureau")
    direction = models.ForeignKey(
        'organizations.Direction',
        on_delete=models.PROTECT,
        related_name='localisations',
        verbose_name="Direction"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nom} ({self.direction})"

    class Meta:
        verbose_name = "Localisation"
        verbose_name_plural = "Localisations"
        ordering = ['direction', 'nom']


class TicketMaintenance(models.Model):
    class Statut(models.TextChoices):
        OUVERT = 'ouvert', 'Ouvert'
        EN_COURS = 'en_cours', 'En cours'
        RESOLU = 'resolu', 'Résolu'
        FERME = 'ferme', 'Fermé'

    class Priorite(models.TextChoices):
        BASSE = 'basse', 'Basse'
        MOYENNE = 'moyenne', 'Moyenne'
        HAUTE = 'haute', 'Haute'
        CRITIQUE = 'critique', 'Critique'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    numero_ticket = models.CharField(max_length=50, unique=True, verbose_name="Numéro de ticket")
    actif = models.ForeignKey(Actif, on_delete=models.PROTECT, related_name='tickets', verbose_name="Actif")
    titre = models.CharField(max_length=200, verbose_name="Titre")
    description = models.TextField(verbose_name="Description")
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.OUVERT, verbose_name="Statut")
    priorite = models.CharField(max_length=20, choices=Priorite.choices, default=Priorite.MOYENNE, verbose_name="Priorité")
    assigne_a = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tickets_assignes',
        verbose_name="Assigné à"
    )
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='tickets_crees',
        verbose_name="Créé par"
    )
    date_ouverture = models.DateTimeField(auto_now_add=True, verbose_name="Date d'ouverture")
    date_resolution = models.DateTimeField(blank=True, null=True, verbose_name="Date de résolution")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")

    def __str__(self):
        return f"{self.numero_ticket} - {self.titre}"

    class Meta:
        verbose_name = "Ticket de maintenance"
        verbose_name_plural = "Tickets de maintenance"
        ordering = ['-date_ouverture']


class PieceJointe(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fichier = models.FileField(upload_to='attachments/', verbose_name="Fichier")
    nom_original = models.CharField(max_length=255, verbose_name="Nom original")
    type_mime = models.CharField(max_length=100, verbose_name="Type MIME")
    taille = models.PositiveIntegerField(verbose_name="Taille (octets)")
    actif = models.ForeignKey(Actif, on_delete=models.CASCADE, related_name='pieces_jointes', verbose_name="Actif", blank=True, null=True)
    ticket = models.ForeignKey(TicketMaintenance, on_delete=models.CASCADE, related_name='pieces_jointes', verbose_name="Ticket", blank=True, null=True)
    uploade_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='pieces_jointes_uploadees',
        verbose_name="Uploadé par"
    )
    date_upload = models.DateTimeField(auto_now_add=True, verbose_name="Date d'upload")

    def __str__(self):
        return self.nom_original

    class Meta:
        verbose_name = "Pièce jointe"
        verbose_name_plural = "Pièces jointes"
        ordering = ['-date_upload']


class DemandeBesoin(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        APPROUVE = 'approuve', 'Approuvé'
        REFUSE = 'refuse', 'Refusé'
        COMMANDE = 'commande', 'Commandé'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    numero_demande = models.CharField(max_length=50, unique=True, verbose_name="Numéro de demande")
    type_actif_demande = models.CharField(max_length=100, verbose_name="Type d'actif demandé")
    quantite = models.PositiveIntegerField(default=1, verbose_name="Quantité")
    justification = models.TextField(verbose_name="Justification")
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EN_ATTENTE, verbose_name="Statut")
    demandeur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='demandes',
        verbose_name="Demandeur"
    )
    direction = models.ForeignKey(
        'organizations.Direction',
        on_delete=models.PROTECT,
        related_name='demandes',
        verbose_name="Direction"
    )
    date_demande = models.DateTimeField(auto_now_add=True, verbose_name="Date de demande")
    date_traitement = models.DateTimeField(blank=True, null=True, verbose_name="Date de traitement")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")

    def __str__(self):
        return f"{self.numero_demande} - {self.type_actif_demande}"

    class Meta:
        verbose_name = "Demande de besoin"
        verbose_name_plural = "Demandes de besoins"
        ordering = ['-date_demande']


class HistoriqueStatutActif(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actif = models.ForeignKey(Actif, on_delete=models.CASCADE, related_name='historique_statuts', verbose_name="Actif")
    ancien_statut = models.CharField(max_length=20, verbose_name="Ancien statut")
    nouveau_statut = models.CharField(max_length=20, verbose_name="Nouveau statut")
    change_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='changements_statut',
        verbose_name="Changé par"
    )
    date_changement = models.DateTimeField(auto_now_add=True, verbose_name="Date de changement")
    raison = models.TextField(blank=True, null=True, verbose_name="Raison")

    def __str__(self):
        return f"{self.actif} : {self.ancien_statut} → {self.nouveau_statut}"

    class Meta:
        verbose_name = "Historique de statut d'actif"
        verbose_name_plural = "Historiques de statut d'actifs"
        ordering = ['-date_changement']
