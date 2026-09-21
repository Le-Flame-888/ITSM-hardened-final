# ADR-005: Transform Asset into Abstract Base Entity

## Status
Accepted

## Context
The current `Actif` model is a concrete entity that represents all types of IT assets (PCs, servers, printers, scanners, routers, switches). This monolithic model has several limitations:

1. **Type-Specific Attributes**: Different asset types have different attributes (e.g., servers have CPU/RAM specs, printers have page counts, software has license keys)
2. **Validation Complexity**: Validation logic must check asset type and apply type-specific rules
3. **Future Extensibility**: Adding new asset types (VMs, SSL certificates, cloud resources, subscriptions) requires modifying the base model
4. **Query Complexity**: Filtering by asset type requires checking a type field rather than using model inheritance
5. **Code Duplication**: Type-specific logic is scattered throughout the codebase

The current model also doesn't support:
- Software assets as a distinct concept
- Virtual machines
- SSL certificates
- Cloud resources (AWS, Azure instances)
- Subscriptions (SaaS services)

## Decision
We will transform the Asset entity into an abstract base class with concrete implementations for different asset types. This follows the Domain-Driven Design principle of using inheritance to model specialized entities.

### New Asset Model Hierarchy

#### Base Asset Entity (Abstract)
```python
class Asset(models.Model):
    """Abstract base entity for all asset types"""
    
    class AssetType(models.TextChoices):
        HARDWARE = 'hardware', 'Hardware Asset'
        SOFTWARE = 'software', 'Software Asset'
        VIRTUAL_MACHINE = 'virtual_machine', 'Virtual Machine'
        SSL_CERTIFICATE = 'ssl_certificate', 'SSL Certificate'
        CLOUD_RESOURCE = 'cloud_resource', 'Cloud Resource'
        SUBSCRIPTION = 'subscription', 'Subscription'
    
    class AssetStatus(models.TextChoices):
        EN_STOCK = 'en_stock', 'En stock'
        ATTRIBUE = 'attribue', 'Attribué'
        EN_PANNE = 'en_panne', 'En panne'
        EN_REPARATION = 'en_reparation', 'En réparation'
        HORS_SERVICE = 'hors_service', 'Hors service'
        REFORME = 'reforme', 'Réformé'
        PERDU = 'perdu', 'Perdu'
        VOLE = 'vole', 'Volé'
    
    # Common attributes for all assets
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    asset_tag = models.CharField(max_length=50, unique=True, blank=True, null=True)
    designation = models.CharField(max_length=200, blank=True, null=True)
    asset_type = models.CharField(max_length=50, choices=AssetType.choices)
    status = models.CharField(max_length=20, choices=AssetStatus.choices, default=AssetStatus.EN_STOCK)
    categorie = models.ForeignKey('AssetCategory', on_delete=models.PROTECT, related_name='assets')
    
    # Procurement information
    date_achat = models.DateField()
    fournisseur = models.ForeignKey('procurement.Supplier', on_delete=models.SET_NULL, null=True)
    marche_bc = models.CharField(max_length=100, blank=True, null=True)
    
    # Organizational information
    direction = models.ForeignKey('organizations.Direction', on_delete=models.PROTECT, related_name='assets')
    localisation = models.ForeignKey('organizations.Location', on_delete=models.SET_NULL, null=True)
    
    # Metadata
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True  # This is an abstract base class
```

#### HardwareAsset
```python
class HardwareAsset(Asset):
    """Concrete implementation for physical hardware assets"""
    
    class HardwareType(models.TextChoices):
        PC = 'pc', 'Ordinateur'
        SERVEUR = 'serveur', 'Serveur'
        IMPRIMANTE = 'imprimante', 'Imprimante'
        SCANNER = 'scanner', 'Scanner'
        ROUTEUR = 'routeur', 'Routeur'
        SWITCH = 'switch', 'Switch'
        AUTRE = 'autre', 'Autre'
    
    hardware_type = models.CharField(max_length=20, choices=HardwareType.choices)
    marque = models.CharField(max_length=100)
    modele = models.CharField(max_length=100)
    numero_serie = models.CharField(max_length=150, unique=True)
    numero_inventaire = models.CharField(max_length=100, unique=True, blank=True, null=True)
    
    # Hardware-specific attributes
    fin_garantie = models.DateField()
    specifications = models.JSONField(blank=True, null=True)  # CPU, RAM, Storage, etc.
    
    def clean(self):
        super().clean()
        if self.date_achat and self.fin_garantie and self.date_achat > self.fin_garantie:
            raise ValidationError({'fin_garantie': 'Warranty end must be after purchase date'})
```

#### SoftwareAsset
```python
class SoftwareAsset(Asset):
    """Concrete implementation for software assets"""
    
    nom_logiciel = models.CharField(max_length=150)
    editeur = models.CharField(max_length=100)
    version = models.CharField(max_length=50, blank=True, null=True)
    nombre_licences = models.PositiveIntegerField(default=1)
    date_expiration = models.DateField(blank=True, null=True)
    
    # Software-specific attributes
    plateforme = models.CharField(max_length=100, blank=True, null=True)  # Windows, Linux, etc.
    architecture = models.CharField(max_length=50, blank=True, null=True)  # x86, x64, ARM
    
    def clean(self):
        super().clean()
        if self.date_expiration and self.date_expiration < timezone.now().date():
            raise ValidationError({'date_expiration': 'License cannot be expired'})
```

#### VirtualMachine (Future)
```python
class VirtualMachine(Asset):
    """Virtual machine assets"""
    hypervisor = models.CharField(max_length=100)  # VMware, Hyper-V, etc.
    vcpu_count = models.PositiveIntegerField()
    memory_gb = models.PositiveIntegerField()
    storage_gb = models.PositiveIntegerField()
    host_server = models.ForeignKey(HardwareAsset, on_delete=models.SET_NULL, null=True)
```

#### SSLCertificate (Future)
```python
class SSLCertificate(Asset):
    """SSL certificate assets"""
    domain = models.CharField(max_length=255)
    certificate_authority = models.CharField(max_length=100)
    issuer = models.CharField(max_length=100)
    valid_from = models.DateField()
    valid_until = models.DateField()
    certificate_key = EncryptedCharField()  # Encrypted private key
```

#### CloudResource (Future)
```python
class CloudResource(Asset):
    """Cloud infrastructure assets"""
    class CloudProvider(models.TextChoices):
        AWS = 'aws', 'Amazon Web Services'
        AZURE = 'azure', 'Microsoft Azure'
        GCP = 'gcp', 'Google Cloud Platform'
    
    cloud_provider = models.CharField(max_length=20, choices=CloudProvider.choices)
    resource_id = models.CharField(max_length=255)  # Instance ID, ARN, etc.
    resource_type = models.CharField(max_length=100)  # EC2, VM, Function, etc.
    region = models.CharField(max_length=50)
    monthly_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
```

#### Subscription (Future)
```python
class Subscription(Asset):
    """SaaS subscription assets"""
    service_name = models.CharField(max_length=150)
    plan = models.CharField(max_length=100)
    subscriber_count = models.PositiveIntegerField()
    billing_cycle = models.CharField(max_length=50)  # Monthly, Yearly
    next_billing_date = models.DateField()
```

### Migration Strategy
1. Create new Asset models with inheritance hierarchy
2. Create data migration to convert existing Actif records to HardwareAsset
3. Update foreign key references throughout the codebase
4. Update serializers to handle polymorphic assets
5. Update viewsets with backward compatibility
6. Deprecate old Actif model after transition period

### Polymorphic Queries
Use Django's polymorphic queries or custom managers to query across asset types:

```python
# Get all assets of any type
all_assets = Asset.objects.all()  # Returns concrete instances

# Get only hardware assets
hardware_assets = HardwareAsset.objects.all()

# Filter by asset type
servers = HardwareAsset.objects.filter(hardware_type=HardwareAsset.HardwareType.SERVEUR)
```

## Consequences
### Positive
- **Type Safety**: Each asset type has its own model with type-specific attributes
- **Extensibility**: New asset types can be added without modifying existing models
- **Clear Validation**: Validation logic is specific to each asset type
- **Better Queries**: Can query specific asset types directly
- **Future-Proof**: Supports VMs, SSL certificates, cloud resources, subscriptions
- **Clean Code**: Type-specific logic is encapsulated in respective models

### Negative
- **Data Migration**: Requires migration of existing Actif records to HardwareAsset
- **Query Complexity**: Some queries need to handle multiple asset types
- **More Models**: Increases number of models in the system
- **Backward Compatibility**: Need to maintain compatibility during transition

### Mitigation Strategies
- Use Django migrations for safe data transformation
- Implement polymorphic serializers for API responses
- Create base repository classes for common operations
- Document the asset type hierarchy clearly
- Provide backward-compatible API endpoints during transition

## Alternatives Considered
1. **Keep single Actif model with type field**: Rejected due to lack of type-specific attributes
2. **Use JSON field for type-specific attributes**: Rejected as it loses type safety
3. **Use composition instead of inheritance**: Rejected as inheritance better models the "is-a" relationship

## References
- Domain-Driven Design: Entities and Value Objects
- Django Model Inheritance
- Polymorphic Models in Django
