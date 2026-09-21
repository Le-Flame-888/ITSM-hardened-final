# ADR-002: Split Assets Module into Multiple Bounded Contexts

## Status
Accepted

## Context
The current `assets` module has grown to encompass multiple business responsibilities:
- Asset lifecycle management (Actif model)
- Asset assignments (Attribution model)
- Software licenses (Licence model)
- Maintenance tickets (TicketMaintenance model)
- Procurement entities (Fournisseur, Contrat models)
- Inventory management (Localisation, CategorieActif models)
- File attachments (PieceJointe model)
- Need requests (DemandeBesoin model)
- Status history (HistoriqueStatutActif model)

This violates the Single Responsibility Principle and makes the module difficult to maintain, test, and extend. The module has become a "god module" that knows too much about many different business domains.

## Decision
We will split the assets module into multiple bounded contexts, each with a clear, single responsibility:

### New Domain Structure

#### 1. **assets** - Asset Domain Models Only
- **Responsibility**: Core asset entity and its attributes
- **Models**:
  - `Asset` (abstract base entity)
  - `HardwareAsset` (inherits from Asset)
  - `SoftwareAsset` (inherits from Asset)
  - `AssetCategory` (renamed from CategorieActif)
  - `AssetStatus` (enum for asset states)

#### 2. **inventory** - Inventory Management
- **Responsibility**: Asset discovery, synchronization, Excel import/export
- **Models**:
  - `InventoryItem` (links Asset to physical location)
  - `InventorySync` (synchronization records)
  - `InventoryValidation` (validation rules and results)
- **Services**:
  - Asset discovery service
  - Excel import/export service
  - Bulk update service
  - Inventory validation service

#### 3. **assignments** - Asset Assignment Lifecycle
- **Responsibility**: Asset assignment, transfer, and return operations
- **Models**:
  - `Assignment` (renamed from Attribution)
  - `AssignmentHistory` (tracks assignment changes)
  - `AssignmentTemplate` (predefined assignment patterns)
- **Services**:
  - Assignment service
  - Transfer service
  - Return service

#### 4. **maintenance** - Maintenance Management
- **Responsibility**: Maintenance tickets and repair workflow
- **Models**:
  - `MaintenanceTicket` (renamed from TicketMaintenance)
  - `MaintenanceWorkflow` (workflow states and transitions)
  - `MaintenanceTechnician` (technician assignments)
- **Services**:
  - Ticket creation service
  - Workflow management service
  - Technician assignment service

#### 5. **licenses** - Software License Management
- **Responsibility**: Software licenses and their lifecycle
- **Models**:
  - `SoftwareLicense` (renamed from Licence)
  - `LicensePool` (license pooling and allocation)
  - `LicenseAllocation` (tracks license to asset assignments)
- **Services**:
  - License allocation service
  - Expiration monitoring service
  - Compliance checking service

#### 6. **procurement** - Procurement Management
- **Responsibility**: Suppliers, contracts, purchase orders, and warranties
- **Models**:
  - `Supplier` (renamed from Fournisseur)
  - `Contract` (enhanced from Contrat)
  - `PurchaseOrder` (new entity)
  - `Warranty` (new entity, extracted from Actif)
  - `ProcurementRequest` (enhanced from DemandeBesoin)
- **Services**:
  - Supplier management service
  - Contract management service
  - Purchase order service
  - Warranty tracking service

#### 7. **notifications** - Notification Management
- **Responsibility**: Notification channels and delivery
- **Models**:
  - `Notification` (base notification entity)
  - `EmailNotification` (email-specific attributes)
  - `InAppNotification` (in-app notification attributes)
  - `NotificationPreference` (user notification settings)
- **Services**:
  - Email notification service
  - In-app notification service
  - Notification preference service

### Migration Strategy
1. Create new Django apps for each domain
2. Create new models in respective domains
3. Create data migration to move existing data to new tables
4. Update foreign key relationships
5. Update serializers and viewsets
6. Update API endpoints with backward compatibility layer
7. Deprecate old models after transition period

## Consequences
### Positive
- **Single Responsibility**: Each domain has one clear purpose
- **Improved Maintainability**: Easier to locate and modify business logic
- **Better Testability**: Each domain can be tested independently
- **Clearer API**: Endpoints organized by business domain
- **Reusability**: Services can be reused across domains
- **Future Extensibility**: Easy to add new features to specificdomains

### Negative
- **Data Migration Complexity**: Requires careful data migration between tables
- **Temporary Code Duplication**: Backward compatibility layer during transition
- **Increased Initial Effort**: Creating multiple new apps and models
- **Cross-Domain Queries**: Some queries will need to join multiple domains

### Mitigation Strategies
- Use Django migrations for safe data transformation
- Implement backward compatibility layer in viewsets
- Create comprehensive integration tests
- Use domain events for cross-domain communication
- Document all API changes clearly

## Alternatives Considered
1. **Keep assets module as-is**: Rejected due to maintainability issues
2. **Split into fewer modules**: Rejected as it wouldn't provide sufficient separation
3. **Use microservices**: Rejected due to operational complexity

## References
- SOLID Principles
- Domain-Driven Design: Bounded Contexts
- Refactoring: Improving the Design of Existing Code
