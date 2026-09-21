# Database Migration Plan

This document outlines the database migrations required for the DDD refactoring.

## Overview

The DDD refactoring introduces new domain entities that need corresponding Django ORM models and database migrations. This plan provides the schema definitions for each domain.

## Migration Strategy

1. **Phase 1**: Create Django ORM models for each domain entity
2. **Phase 2**: Generate migrations using `python manage.py makemigrations`
3. **Phase 3**: Review and customize migrations as needed
4. **Phase 4**: Apply migrations using `python manage.py migrate`
5. **Phase 5**: Create data migration scripts to migrate existing data

## Domain Model Schemas

### Inventory Domain

#### InventoryItem Model
```python
class InventoryItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    asset_tag = models.CharField(max_length=50, unique=True, null=True)
    asset_type = models.CharField(max_length=50)
    marque = models.CharField(max_length=150)
    modele = models.CharField(max_length=150)
    numero_serie = models.CharField(max_length=150, unique=True)
    status = models.CharField(max_length=50, default='discovered')
    category_id = models.UUIDField(null=True)
    date_achat = models.DateField(null=True)
    fin_garantie = models.DateField(null=True)
    specifications = models.JSONField(default=dict)
    fournisseur_id = models.UUIDField(null=True)
    location_id = models.UUIDField(null=True)
    discovered_at = models.DateTimeField(auto_now_add=True)
    last_synced_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### InventorySync Model
```python
class InventorySync(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sync_type = models.CharField(max_length=50)
    status = models.CharField(max_length=50, default='pending')
    started_at = models.DateTimeField(null=True)
    completed_at = models.DateTimeField(null=True)
    total_items = models.IntegerField(default=0)
    processed_items = models.IntegerField(default=0)
    failed_items = models.IntegerField(default=0)
    error_message = models.TextField(null=True)
    synced_by_id = models.UUIDField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

### Assignments Domain

#### Assignment Model
```python
class Assignment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    asset_id = models.UUIDField()
    assigned_to_id = models.UUIDField()
    assigned_to_type = models.CharField(max_length=50, default='user')
    assignment_type = models.CharField(max_length=50, default='permanent')
    status = models.CharField(max_length=50, default='pending')
    start_date = models.DateField(null=True)
    end_date = models.DateField(null=True)
    location_id = models.UUIDField(null=True)
    purpose = models.TextField(null=True)
    notes = models.TextField(null=True)
    assigned_by_id = models.UUIDField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### AssignmentHistory Model
```python
class AssignmentHistory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    assignment_id = models.UUIDField()
    change_type = models.CharField(max_length=50)
    old_status = models.CharField(max_length=50, null=True)
    new_status = models.CharField(max_length=50, null=True)
    old_assigned_to_id = models.UUIDField(null=True)
    new_assigned_to_id = models.UUIDField(null=True)
    changed_by_id = models.UUIDField(null=True)
    change_description = models.TextField(null=True)
    metadata = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
```

### Maintenance Domain

#### MaintenanceTicket Model
```python
class MaintenanceTicket(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_number = models.CharField(max_length=50, unique=True, null=True)
    asset_id = models.UUIDField()
    category = models.CharField(max_length=50, default='hardware')
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=50, default='open')
    priority = models.CharField(max_length=50, default='medium')
    assigned_to_id = models.UUIDField(null=True)
    reported_by_id = models.UUIDField(null=True)
    location_id = models.UUIDField(null=True)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    actual_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    resolution_notes = models.TextField(null=True)
    opened_at = models.DateTimeField(auto_now_add=True)
    assigned_at = models.DateTimeField(null=True)
    resolved_at = models.DateTimeField(null=True)
    closed_at = models.DateTimeField(null=True)
    estimated_resolution_date = models.DateField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### MaintenanceHistory Model
```python
class MaintenanceHistory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_id = models.UUIDField()
    change_type = models.CharField(max_length=50)
    old_status = models.CharField(max_length=50, null=True)
    new_status = models.CharField(max_length=50, null=True)
    old_priority = models.CharField(max_length=50, null=True)
    new_priority = models.CharField(max_length=50, null=True)
    old_assigned_to_id = models.UUIDField(null=True)
    new_assigned_to_id = models.UUIDField(null=True)
    changed_by_id = models.UUIDField(null=True)
    change_description = models.TextField(null=True)
    metadata = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
```

### Licenses Domain

#### SoftwareLicense Model
```python
class SoftwareLicense(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    license_key = models.CharField(max_length=200, unique=True, null=True)
    software_name = models.CharField(max_length=150)
    publisher = models.CharField(max_length=150)
    version = models.CharField(max_length=50, null=True)
    license_type = models.CharField(max_length=50, default='perpetual')
    status = models.CharField(max_length=50, default='active')
    total_seats = models.IntegerField(default=1)
    used_seats = models.IntegerField(default=0)
    purchase_date = models.DateField(null=True)
    expiration_date = models.DateField(null=True)
    renewal_date = models.DateField(null=True)
    cost = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    currency = models.CharField(max_length=3, default='USD')
    support_level = models.CharField(max_length=50, null=True)
    notes = models.TextField(null=True)
    purchased_by_id = models.UUIDField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### LicenseAllocation Model
```python
class LicenseAllocation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    license_id = models.UUIDField()
    asset_id = models.UUIDField()
    allocated_at = models.DateTimeField(auto_now_add=True)
    deallocated_at = models.DateTimeField(null=True)
    allocated_by_id = models.UUIDField(null=True)
    deallocated_by_id = models.UUIDField(null=True)
    notes = models.TextField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

### Procurement Domain

#### Supplier Model
```python
class Supplier(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150)
    supplier_type = models.CharField(max_length=50, default='mixed')
    contact_person = models.CharField(max_length=150, null=True)
    email = models.EmailField(null=True)
    phone = models.CharField(max_length=50, null=True)
    address = models.TextField(null=True)
    city = models.CharField(max_length=100, null=True)
    country = models.CharField(max_length=100, default='Morocco')
    tax_id = models.CharField(max_length=50, null=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0.0)
    is_active = models.BooleanField(default=True)
    notes = models.TextField(null=True)
    created_by_id = models.UUIDField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### Contract Model
```python
class Contract(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    contract_number = models.CharField(max_length=50, unique=True, null=True)
    supplier_id = models.UUIDField()
    contract_type = models.CharField(max_length=50, default='purchase')
    status = models.CharField(max_length=50, default='draft')
    start_date = models.DateField(null=True)
    end_date = models.DateField(null=True)
    value = models.DecimalField(max_digits=12, decimal_places=2, null=True)
    currency = models.CharField(max_length=3, default='MAD')
    description = models.TextField(null=True)
    terms_and_conditions = models.TextField(null=True)
    renewal_option = models.BooleanField(default=False)
    auto_renew = models.BooleanField(default=False)
    notice_period_days = models.IntegerField(default=30)
    approved_by_id = models.UUIDField(null=True)
    approved_at = models.DateTimeField(null=True)
    notes = models.TextField(null=True)
    created_by_id = models.UUIDField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### PurchaseOrder Model
```python
class PurchaseOrder(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    po_number = models.CharField(max_length=50, unique=True, null=True)
    supplier_id = models.UUIDField()
    contract_id = models.UUIDField(null=True)
    status = models.CharField(max_length=50, default='draft')
    order_date = models.DateTimeField(null=True)
    expected_delivery_date = models.DateField(null=True)
    actual_delivery_date = models.DateField(null=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True)
    currency = models.CharField(max_length=3, default='MAD')
    items = models.JSONField(default=list)
    billing_address = models.TextField(null=True)
    shipping_address = models.TextField(null=True)
    payment_terms = models.CharField(max_length=100, null=True)
    notes = models.TextField(null=True)
    requested_by_id = models.UUIDField(null=True)
    approved_by_id = models.UUIDField(null=True)
    approved_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### Warranty Model
```python
class Warranty(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    asset_id = models.UUIDField()
    warranty_type = models.CharField(max_length=50, default='standard')
    status = models.CharField(max_length=50, default='active')
    start_date = models.DateField(null=True)
    end_date = models.DateField(null=True)
    provider = models.CharField(max_length=150, null=True)
    contract_number = models.CharField(max_length=50, null=True)
    coverage_details = models.TextField(null=True)
    terms = models.TextField(null=True)
    deductible = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    currency = models.CharField(max_length=3, default='MAD')
    notes = models.TextField(null=True)
    created_by_id = models.UUIDField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

### Events Domain

#### AssetEvent Model
```python
class AssetEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    asset_id = models.UUIDField()
    event_type = models.CharField(max_length=50)
    severity = models.CharField(max_length=50, default='info')
    title = models.CharField(max_length=200)
    description = models.TextField(null=True)
    event_data = models.JSONField(default=dict)
    user_id = models.UUIDField(null=True)
    correlation_id = models.CharField(max_length=100, null=True)
    metadata = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### AssetTimeline Model
```python
class AssetTimeline(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    asset_id = models.UUIDField(unique=True)
    event_ids = models.JSONField(default=list)
    summary = models.TextField(null=True)
    metadata = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

### Notifications Domain

#### Notification Model
```python
class Notification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient_id = models.UUIDField()
    channels = models.JSONField(default=list)
    status = models.CharField(max_length=50, default='pending')
    priority = models.CharField(max_length=50, default='normal')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    template_id = models.UUIDField(null=True)
    template_data = models.JSONField(default=dict)
    metadata = models.JSONField(default=dict)
    sent_at = models.DateTimeField(null=True)
    delivered_at = models.DateTimeField(null=True)
    read_at = models.DateTimeField(null=True)
    error_message = models.TextField(null=True)
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### NotificationTemplate Model
```python
class NotificationTemplate(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=50, unique=True)
    channel = models.CharField(max_length=50, default='email')
    subject_template = models.CharField(max_length=200, null=True)
    message_template = models.TextField()
    variables = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    description = models.TextField(null=True)
    created_by_id = models.UUIDField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

## Migration Execution Steps

1. **Create Django ORM models** in each app's `models.py` based on the schemas above
2. **Generate migrations**:
   ```bash
   python manage.py makemigrations inventory
   python manage.py makemigrations assignments
   python manage.py makemigrations maintenance
   python manage.py makemigrations licenses
   python manage.py makemigrations procurement
   python manage.py makemigrations events
   python manage.py makemigrations notifications
   ```
3. **Review migrations** to ensure they match the expected schemas
4. **Apply migrations**:
   ```bash
   python manage.py migrate
   ```
5. **Create data migrations** to migrate existing data from legacy models to new domain models

## Backward Compatibility

To preserve backward compatibility:
- Keep existing `assets/models.py` models intact
- Create new models alongside legacy models
- Use data migrations to sync data between legacy and new models
- Gradually migrate API endpoints to use new models
- Deprecate legacy models after full migration is complete
