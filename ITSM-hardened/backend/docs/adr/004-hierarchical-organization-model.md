# ADR-004: Hierarchical Organization Model

## Status
Accepted

## Context
The original organization model used a flat structure with a single `Direction` entity. This limited the ability to represent the actual government administrative hierarchy (Ministry → Direction → Service → Office → Location). The flat structure caused:

- Inability to represent organizational hierarchy accurately
- Difficulty in assigning assets to specific organizational units
- Limited reporting capabilities by organization level
- Challenges in implementing organizational-based access control

## Decision
We will implement a hierarchical organization model with five levels:

1. **Ministry**: Top-level organizational unit (e.g., Ministry of Tourism)
2. **Direction**: Directorate level (e.g., DSI, DRH)
3. **Service**: Service/department level (e.g., Service Réseau)
4. **Office**: Physical office space
5. **Location**: Specific location details (building, floor, room)

### Implementation Details

1. **Entity Relationships**:
   - Ministry has many Directions
   - Direction has many Services (and can have sub-Directions)
   - Service has many Offices
   - Office has many Locations

2. **Hierarchical Navigation**:
   - Parent-child relationships for tree traversal
   - Path queries for organizational hierarchy
   - Aggregation at each level

3. **Asset Assignment**:
   - Assets can be assigned at any level
   - Inheritance of organizational context
   - Location tracking for physical assets

### Benefits

- Accurate representation of government hierarchy
- Flexible asset assignment at any organizational level
- Better reporting by organizational unit
- Foundation for role-based access control
- Support for organizational changes over time

## Consequences

### Positive
- Accurate organizational modeling
- Flexible asset assignment
- Better reporting capabilities
- Support for access control
- Scalable for complex hierarchies

### Negative
- Increased complexity in queries
- More joins for hierarchical data
- Potential for deep hierarchies
- Migration complexity from flat model

### Mitigation
- Use materialized paths for efficient hierarchy queries
- Implement caching for frequently accessed hierarchies
- Provide migration scripts for existing data
- Limit hierarchy depth where practical
- Use recursive CTEs for complex queries

## References
- Hierarchical Data Models by SQL Server
- Tree and Hierarchical Data in SQL by Bill Karwin
