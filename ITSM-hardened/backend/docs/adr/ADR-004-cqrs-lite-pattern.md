# ADR-004: Implement CQRS-Lite Pattern

## Status
Accepted

## Context
The current Django REST Framework viewsets mix read and write operations in the same classes. While this works for simple CRUD operations, it becomes problematic for complex business operations that require:

- Complex validation logic
- Multiple database operations in a single transaction
- Business rule enforcement
- Event generation
- Notification triggering
- Different permissions for read vs write operations

As the system grows with more complex business logic, the current approach will lead to:
- Bloated viewsets with mixed responsibilities
- Difficult to test business logic in isolation
- Harder to optimize read vs write operations separately
- Inconsistent business rule enforcement

## Decision
We will implement a lightweight CQRS (Command Query Responsibility Segregation) pattern. This is not full CQRS with separate read/write databases, but rather a separation of concerns at the application layer.

### Architecture

#### Commands (Write Operations)
Commands represent intent to change system state. Each command is a simple data structure with validation.

```python
# commands/create_asset.py
from dataclasses import dataclass
from typing import Optional
from core.domain.value_objects import AssetType, AssetStatus

@dataclass
class CreateAssetCommand:
    asset_type: AssetType
    designation: str
    marque: str
    modele: str
    numero_serie: str
    date_achat: datetime
    fin_garantie: datetime
    direction_id: UUID
    fournisseur_id: Optional[UUID] = None
    created_by_id: UUID = None
    
    def validate(self):
        # Command-specific validation
        if not self.numero_serie:
            raise ValidationError("Serial number is required")
        if self.date_achat > self.fin_garantie:
            raise ValidationError("Warranty end date must be after purchase date")
```

#### Command Handlers
Command handlers contain business logic and orchestrate domain operations.

```python
# command_handlers/create_asset_handler.py
class CreateAssetHandler:
    def __init__(self, asset_repository, event_bus):
        self.asset_repository = asset_repository
        self.event_bus = event_bus
    
    def handle(self, command: CreateAssetCommand) -> Asset:
        # 1. Validate command
        command.validate()
        
        # 2. Check business rules
        if self.asset_repository.exists_by_serial(command.numero_serie):
            raise ValidationError("Asset with this serial number already exists")
        
        # 3. Create domain entity
        asset = Asset(
            type=command.asset_type,
            designation=command.designation,
            marque=command.marque,
            modele=command.modele,
            numero_serie=command.numero_serie,
            date_achat=command.date_achat,
            fin_garantie=command.fin_garantie,
            direction_id=command.direction_id,
            fournisseur_id=command.fournisseur_id,
            created_by_id=command.created_by_id
        )
        
        # 4. Persist
        self.asset_repository.save(asset)
        
        # 5. Emit event
        event = AssetCreatedEvent(
            asset_id=asset.id,
            asset_data=asset.to_dict(),
            caused_by=command.created_by_id
        )
        self.event_bus.publish(event)
        
        return asset
```

#### Queries (Read Operations)
Queries represent requests for data without side effects.

```python
# queries/get_asset_details.py
@dataclass
class GetAssetDetailsQuery:
    asset_id: UUID
    include_history: bool = False
    include_assignments: bool = False

# query_handlers/get_asset_details_handler.py
class GetAssetDetailsHandler:
    def __init__(self, asset_repository, assignment_repository):
        self.asset_repository = asset_repository
        self.assignment_repository = assignment_repository
    
    def handle(self, query: GetAssetDetailsQuery) -> AssetDetailsDTO:
        asset = self.asset_repository.get(query.asset_id)
        
        details = AssetDetailsDTO(
            asset=asset,
            events=[],
            assignments=[]
        )
        
        if query.include_history:
            details.events = self.asset_repository.get_events(asset.id)
        
        if query.include_assignments:
            details.assignments = self.assignment_repository.get_by_asset(asset.id)
        
        return details
```

#### ViewSet Integration
Viewsets will delegate to command handlers and query handlers.

```python
class AssetViewSet(viewsets.ModelViewSet):
    def create(self, request):
        command = CreateAssetCommand(**request.data, created_by_id=request.user.id)
        handler = CreateAssetHandler(self.asset_repository, self.event_bus)
        asset = handler.handle(command)
        serializer = AssetSerializer(asset)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def retrieve(self, request, pk=None):
        query = GetAssetDetailsQuery(
            asset_id=pk,
            include_history=request.query_params.get('history', False),
            include_assignments=request.query_params.get('assignments', False)
        )
        handler = GetAssetDetailsHandler(self.asset_repository, self.assignment_repository)
        details = handler.handle(query)
        return Response(AssetDetailsDTOSerializer(details).data)
```

### Standard Commands
- CreateAssetCommand
- UpdateAssetCommand
- AssignAssetCommand
- TransferAssetCommand
- ReturnAssetCommand
- RetireAssetCommand
- StartMaintenanceCommand
- FinishMaintenanceCommand

### Standard Queries
- GetAssetDetailsQuery
- SearchAssetsQuery
- InventoryStatisticsQuery
- DashboardQuery
- AssignmentHistoryQuery
- MaintenanceStatusQuery

## Consequences
### Positive
- **Separation of Concerns**: Read and write operations are clearly separated
- **Better Testability**: Business logic can be tested without HTTP layer
- **Reusable Business Logic**: Commands can be executed from multiple sources (API, CLI, tests)
- **Consistent Validation**: Business rules enforced in one place
- **Easier Optimization**: Read and write operations can be optimized separately
- **Clear Intent**: Commands express intent, queries express data needs

### Negative
- **More Code**: Requires additional classes for commands and handlers
- **Learning Curve**: Team needs to understand CQRS pattern
- **Initial Complexity**: Simple CRUD operations become more verbose
- **Overhead**: May be overkill for simple operations

### Mitigation Strategies
- Use CQRS only for complex operations
- Keep simple CRUD in traditional viewsets
- Provide base classes to reduce boilerplate
- Document when to use CQRS vs traditional approach
- Create templates for common command/query patterns

## Alternatives Considered
1. **Continue with current approach**: Rejected due to scalability concerns
2. **Full CQRS with separate databases**: Rejected due to complexity
3. **Service layer only**: Rejected as it doesn't provide sufficient separation

## References
- CQRS pattern by Martin Fowler
- Command Query Responsibility Segregation
- Clean Architecture by Robert C. Martin
