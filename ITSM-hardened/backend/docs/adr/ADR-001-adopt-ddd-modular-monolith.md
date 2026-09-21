# ADR-001: Adopt Domain-Driven Design (DDD) and Modular Monolith Architecture

## Status
Accepted

## Context
The current SIGAI application has a monolithic structure where business logic is scattered across Django apps (authentication, assets, organizations, audit, dashboard). The assets module in particular has grown to encompass multiple responsibilities including asset management, assignments, maintenance, licenses, procurement, and inventory management. This violates the Single Responsibility Principle and makes the codebase difficult to maintain and extend.

The Ministry of Tourism requires an enterprise-grade IT Asset Management platform that can support future ITSM features without requiring major architectural changes. The current architecture does not provide clear boundaries between business domains, making it challenging to:

- Understand and modify business logic
- Test individual components in isolation
- Scale specific domains independently
- Onboard new developers effectively
- Implement new features without affecting existing functionality

## Decision
We will adopt Domain-Driven Design (DDD) principles and implement a Modular Monolith architecture. The system will be organized around business domains (bounded contexts) with clear separation of concerns.

### Key Principles
1. **Bounded Contexts**: Each business domain will have its own explicit boundaries
2. **Ubiquitous Language**: Domain-specific terminology will be used consistently across the codebase
3. **Domain Models**: Rich domain models with business logic encapsulated within entities
4. **Repository Pattern**: Data access will be abstracted through repositories
5. **Service Layer**: Application services will coordinate domain operations
6. **CQRS-Lite**: Separate command and query operations for complex scenarios
7. **Event-Driven**: Business events will be emitted for important state changes

### Target Domain Structure
```
backend/
├── core/                    # Shared kernel (base classes, utilities)
│   ├── domain/              # Base domain entities and value objects
│   ├── infrastructure/     # Shared infrastructure (repositories, events)
│   └── application/         # Common application services
├── identity/                # Identity and access management (refactored from authentication)
├── organizations/           # Organizational hierarchy management
├── assets/                  # Asset domain models only
├── inventory/              # Inventory discovery, synchronization, Excel import/export
├── assignments/            # Asset assignment lifecycle
├── maintenance/            # Maintenance tickets and repair workflow
├── licenses/               # Software licenses
├── procurement/            # Suppliers, Contracts, Purchase Orders, Warranty
├── notifications/          # Notification channels (Email, InApp)
├── dashboard/              # Dashboard analytics and statistics
└── audit/                  # Audit logging (cross-cutting concern)
```

## Consequences
### Positive
- **Clear Domain Boundaries**: Each module has a well-defined responsibility
- **Improved Maintainability**: Business logic is organized by domain, making it easier to locate and modify
- **Better Testability**: Domains can be tested in isolation
- **Easier Onboarding**: New developers can understand specific domains without needing to understand the entire system
- **Future Scalability**: Individual domains can be extracted as microservices if needed
- **Type Safety**: Domain models will use Python type hints throughout

### Negative
- **Initial Complexity**: The refactoring will require significant upfront effort
- **Learning Curve**: Team members need to understand DDD concepts
- **More Files**: The architecture will result in more files and directories
- **Cross-Domain Communication**: Need to carefully manage interactions between domains

### Mitigation Strategies
- Incremental refactoring to minimize disruption
- Comprehensive documentation and diagrams
- Team training on DDD principles
- Use of domain events for loose coupling between domains

## Alternatives Considered
1. **Microservices Architecture**: Rejected due to operational complexity and current team size
2. **Layered Architecture**: Rejected as it doesn't provide sufficient domain separation
3. **Onion Architecture**: Considered but Modular Monolith provides better fit for Django

## References
- Domain-Driven Design by Eric Evans
- Implementing Domain-Driven Design by Vaughn Vernon
- Modular Monolith: A Pattern for Sustainable Software Architecture
