# ADR-006: Implement Hierarchical Organization Model

## Status
Accepted

## Context
The current organization model consists of a single `Direction` entity with a flat structure. This is insufficient for a government ministry which has a complex hierarchical administrative structure. The current limitations include:

1. **No Hierarchy**: Cannot represent the relationship between Ministry → Direction → Service → Office → Location
2. **Limited Organization**: Only one level of organizational units (Direction)
3. **No Geographic Structure**: Cannot represent different offices and their physical locations
4. **Poor Reporting**: Difficult to generate reports by organizational hierarchy
5. **Inflexible**: Cannot adapt to future organizational changes

The Ministry of Tourism requires a proper hierarchical model to:
- Represent the actual organizational structure
- Enable reporting at different organizational levels
- Support asset assignment at appropriate granularity
- Facilitate budget tracking by organizational unit
- Enable access control based on organizational hierarchy

## Decision
We will implement a hierarchical organization model with five levels: Ministry → Direction → Service → Office → Location.

### New Organization Model Hierarchy

#### Ministry (Root Level)
```python
class Ministry(models.Model):
    """Top-level organizational unit (e.g., Ministry of Tourism)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=200, unique=True, verbose_name="Nom du ministère")
    code = models.CharField(max_length=50, unique=True, verbose_name="Code ministère")
    adresse = models.TextField(blank=True, null=True, verbose_name="Adresse")
    telephone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    ministre = models.CharField(max_length=150, blank=True, null=True, verbose_name="Ministre")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = "Ministère"
        verbose_name_plural = "Ministères"
        ordering = ['nom']
```

#### Direction (Second Level)
```python
class Direction(models.Model):
    """Directorate level (e.g., DSI, DRH, Direction Communication)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ministry = models.ForeignKey(Ministry, on_delete=models.CASCADE, related_name='directions')
    nom = models.CharField(max_length=150, verbose_name="Nom de la direction")
    code = models.CharField(max_length=50, unique=True, verbose_name="Code direction")
    direction_parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='sous_directions')
    responsable = models.CharField(max_length=150, blank=True, null=True, verbose_name="Responsable")
    directeur = models.CharField(max_length=150, blank=True, null=True, verbose_name="Directeur")
    budget = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True, verbose_name="Budget annuel")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Direction"
        verbose_name_plural = "Directions"
        unique_together = ['ministry', 'nom']
        ordering = ['ministry', 'nom']
    
    def __str__(self):
        return f"{self.ministry.nom} - {self.nom}"
```

#### Service (Third Level)
```python
class Service(models.Model):
    """Service/Department level (e.g., Service Réseau, Service Développement)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    direction = models.ForeignKey(Direction, on_delete=models.CASCADE, related_name='services')
    nom = models.CharField(max_length=150, verbose_name="Nom du service")
    code = models.CharField(max_length=50, unique=True, verbose_name="Code service")
    chef = models.CharField(max_length=150, blank=True, null=True, verbose_name="Chef de service")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Service"
        verbose_name_plural = "Services"
        unique_together = ['direction', 'nom']
        ordering = ['direction', 'nom']
    
    def __str__(self):
        return f"{self.direction.nom} - {self.nom}"
```

#### Office (Fourth Level)
```python
class Office(models.Model):
    """Office/Bureau level (physical office space)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='offices')
    nom = models.CharField(max_length=150, verbose_name="Nom du bureau")
    code = models.CharField(max_length=50, unique=True, verbose_name="Code bureau")
    capacite = models.PositiveIntegerField(default=0, verbose_name="Capacité (personnes)")
    telephone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Téléphone")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Bureau"
        verbose_name_plural = "Bureaux"
        unique_together = ['service', 'nom']
        ordering = ['service', 'nom']
    
    def __str__(self):
        return f"{self.service.nom} - {self.nom}"
```

#### Location (Fifth Level)
```python
class Location(models.Model):
    """Physical location details (building, floor, room)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    office = models.ForeignKey(Office, on_delete=models.CASCADE, related_name='locations')
    nom = models.CharField(max_length=200, verbose_name="Nom de la localisation")
    batiment = models.CharField(max_length=100, blank=True, null=True, verbose_name="Bâtiment")
    etage = models.CharField(max_length=50, blank=True, null=True, verbose_name="Étage")
    salle = models.CharField(max_length=50, blank=True, null=True, verbose_name="Salle")
    adresse = models.TextField(blank=True, null=True, verbose_name="Adresse complète")
    code_postal = models.CharField(max_length=20, blank=True, null=True, verbose_name="Code postal")
    ville = models.CharField(max_length=100, blank=True, null=True, verbose_name="Ville")
    coordonnees_gps = models.CharField(max_length=100, blank=True, null=True, verbose_name="Coordonnées GPS")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Localisation"
        verbose_name_plural = "Localisations"
        unique_together = ['office', 'nom']
        ordering = ['office', 'batiment', 'etage', 'salle']
    
    def __str__(self):
        location_parts = [self.office.nom]
        if self.batiment:
            location_parts.append(f"Bâtiment {self.batiment}")
        if self.etage:
            location_parts.append(f"Étage {self.etage}")
        if self.salle:
            location_parts.append(f"Salle {self.salle}")
        return " - ".join(location_parts)
```

### Hierarchy Helper Methods
```python
class OrganizationHierarchy:
    """Helper class for navigating organization hierarchy"""
    
    @staticmethod
    def get_full_path(entity):
        """Get full hierarchical path for any organization entity"""
        if isinstance(entity, Location):
            return f"{entity.office.service.direction.ministry.nom} > {entity.office.service.direction.nom} > {entity.office.service.nom} > {entity.office.nom} > {entity.nom}"
        # Similar for other levels
    
    @staticmethod
    def get_all_descendants(direction):
        """Get all services, offices, and locations under a direction"""
        pass
    
    @staticmethod
    def get_assets_at_level(entity):
        """Get all assets at a specific organizational level"""
        pass
```

### Updated Foreign Key References
Several models will be updated to reference the appropriate organizational level:

```python
# CustomUser
class CustomUser(AbstractUser):
    ministry = models.ForeignKey(Ministry, on_delete=models.SET_NULL, null=True)
    direction = models.ForeignKey(Direction, on_delete=models.SET_NULL, null=True)
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True)
    office = models.ForeignKey(Office, on_delete=models.SET_NULL, null=True)

# Asset
class Asset(models.Model):
    ministry = models.ForeignKey(Ministry, on_delete=models.PROTECT)
    direction = models.ForeignKey(Direction, on_delete=models.PROTECT)
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True)
    office = models.ForeignKey(Office, on_delete=models.SET_NULL, null=True)
    location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True)
```

### Migration Strategy
1. Create Ministry model and migrate existing Directions to be under a default Ministry
2. Create Service model and allow grouping of assets by Service
3. Create Office and Location models
4. Update existing Direction records to include ministry reference
5. Create data migration to populate new hierarchy fields
6. Update foreign key references in Asset, CustomUser, and other models
7. Update serializers and viewsets
8. Update API endpoints with backward compatibility

## Consequences
### Positive
- **Accurate Model**: Represents actual organizational structure
- **Better Reporting**: Can generate reports at any hierarchical level
- **Flexible Assignment**: Assets can be assigned at appropriate granularity
- **Budget Tracking**: Can track budgets by organizational unit
- **Access Control**: Can implement hierarchical access control
- **Future-Proof**: Can adapt to organizational changes

### Negative
- **Data Migration**: Requires migration of existing Direction records
- **Increased Complexity**: More models and relationships to manage
- **Query Complexity**: Some queries need to traverse hierarchy
- **Backward Compatibility**: Need to maintain compatibility during transition

### Mitigation Strategies
- Use Django migrations for safe data transformation
- Create helper methods for common hierarchy operations
- Implement backward-compatible API endpoints
- Document the hierarchy structure clearly
- Provide UI for managing organizational hierarchy

## Alternatives Considered
1. **Keep single Direction model**: Rejected as it doesn't represent actual structure
2. **Use adjacency list pattern**: Rejected as it's less readable for this use case
3. **Use nested set pattern**: Rejected as it's overkill for this depth

## References
- Hierarchical Data Models
- Organizational Structure Design Patterns
- Django Foreign Key Relationships
