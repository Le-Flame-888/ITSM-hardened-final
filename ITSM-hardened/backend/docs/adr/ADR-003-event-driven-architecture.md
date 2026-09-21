# ADR-003: Implement Event-Driven Architecture with Asset Events

## Status
Accepted

## Context
The current system lacks a comprehensive audit trail of asset lifecycle events. While there is an `HistoriqueStatutActif` model that tracks status changes, it doesn't capture all important business events such as asset creation, assignments, transfers, maintenance activities, and warranty expirations. This makes it difficult to:

- Reconstruct the complete history of an asset
- Generate accurate reports and analytics
- Implement reactive business logic (e.g., notifications on warranty expiration)
- Debug issues by tracing asset lifecycle
- Comply with audit requirements

## Decision
We will implement an event-driven architecture where every important business action generates a domain event. These events will be stored and used to build asset timelines, trigger notifications, and power analytics.

### Event Model

#### AssetEvent Entity
```python
class AssetEvent(models.Model):
    class EventType(models.TextChoices):
        CREATED = 'created', 'Asset Created'
        UPDATED = 'updated', 'Asset Updated'
        ASSIGNED = 'assigned', 'Asset Assigned'
        TRANSFERRED = 'transferred', 'Asset Transferred'
        RETURNED = 'returned', 'Asset Returned'
        MAINTENANCE_STARTED = 'maintenance_started', 'Maintenance Started'
        MAINTENANCE_COMPLETED = 'maintenance_completed', 'Maintenance Completed'
        WARRANTY_EXPIRED = 'warranty_expired', 'Warranty Expired'
        LICENSE_EXPIRED = 'license_expired', 'License Expired'
        RETIRED = 'retired', 'Asset Retired'
        DELETED = 'deleted', 'Asset Deleted'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    asset = models.ForeignKey('Asset', on_delete=models.CASCADE, related_name='events')
    event_type = models.CharField(max_length=50, choices=EventType.choices)
    event_data = models.JSONField()  # Flexible event-specific data
    occurred_at = models.DateTimeField(auto_now_add=True)
    caused_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    correlation_id = models.CharField(max_length=100)  # For linking related events
```

#### AssetTimeline Entity
```python
class AssetTimeline(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    asset = models.OneToOneField('Asset', on_delete=models.CASCADE, related_name='timeline')
    events = models.ManyToManyField(AssetEvent, related_name='timelines')
    current_state = models.JSONField()  # Current state derived from events
    last_updated = models.DateTimeField(auto_now=True)
```

### Event Generation Strategy

Events will be generated through:
1. **Domain Service Methods**: Business logic in service methods will emit events
2. **Model Signals**: Django post_save/post_delete signals for basic CRUD operations
3. **Command Handlers**: CQRS command handlers will emit events after successful execution

### Event Handlers

Event handlers will:
1. **Persist events** to the AssetEvent table
2. **Update timelines** by rebuilding from event stream
3. **Trigger notifications** based on event types
4. **Update analytics** for dashboard statistics
5. **Publish to message bus** (future: for microservices communication)

### Example Event Flow

```python
# Asset Assignment Event
class AssignAssetCommand:
    def execute(self, asset_id, user_id, assignee_id):
        # 1. Perform business logic
        asset = self.repository.get(asset_id)
        assignment = Assignment(asset=asset, assignee=assignee_id)
        assignment.save()
        
        # 2. Emit event
        event = AssetEvent(
            asset=asset,
            event_type=AssetEvent.EventType.ASSIGNED,
            event_data={
                'assignment_id': str(assignment.id),
                'assignee_id': assignee_id,
                'previous_status': asset.status,
                'new_status': 'assigned'
            },
            caused_by=self.current_user
        )
        event.save()
        
        # 3. Trigger handlers
        self.event_handler.handle(event)
```

## Consequences
### Positive
- **Complete Audit Trail**: Every important action is recorded
- **Replayable History**: Asset state can be reconstructed from events
- **Reactive Business Logic**: Events can trigger notifications and workflows
- **Better Analytics**: Dashboard statistics built from event stream
- **Debugging**: Easy to trace asset lifecycle
- **Temporal Queries**: Can query asset state at any point in time

### Negative
- **Storage Overhead**: Events table will grow large over time
- **Event Ordering**: Need to ensure events are processed in order
- **Event Schema Evolution**: Event data structure may need to evolve
- **Performance**: Rebuilding timeline from events can be expensive
- **Complexity**: Adds another layer to the architecture

### Mitigation Strategies
- Implement event archiving for old events
- Use event versioning for schema evolution
- Cache current state to avoid rebuilding from events
- Implement event batching for performance
- Use database transactions to ensure event consistency

## Alternatives Considered
1. **Continue with current status history**: Rejected as it's insufficient
2. **Use audit logs only**: Rejected as audit logs are for security, not business events
3. **Event sourcing pattern**: Rejected as full event sourcing is too complex for current needs

## References
- Event-Driven Architecture
- Domain Events pattern (Martin Fowler)
- Event Sourcing pattern
