# ER Diagram Documentation

This document describes the Entity-Relationship (ER) diagram for the IT Asset Management (ITAM) system database schema.

## ER Diagram (Mermaid Format)

```mermaid
erDiagram
    %% Assets Domain
    Asset ||--o{ Assignment : "has"
    Asset ||--o{ MaintenanceTicket : "has"
    Asset ||--o{ Warranty : "has"
    Asset ||--o{ AssetEvent : "generates"
    Asset ||--|| AssetTimeline : "has"
    Asset ||--o{ LicenseAllocation : "allocated via"
    
    HardwareAsset {
        uuid id PK
        string asset_tag UK
        string asset_type
        string status
        string hardware_type
        string marque
        string modele
        string numero_serie UK
        uuid category_id FK
        date date_achat
        date fin_garantie
        json specifications
        uuid fournisseur_id FK
        string marche_bc
        uuid ministry_id FK
        uuid direction_id FK
        uuid service_id FK
        uuid office_id FK
        uuid location_id FK
        datetime created_at
        datetime updated_at
    }
    
    SoftwareAsset {
        uuid id PK
        string asset_tag UK
        string asset_type
        string status
        string software_type
        string name
        string version
        string publisher
        string license_key
        date installation_date
        date expiration_date
        datetime created_at
        datetime updated_at
    }
    
    %% Inventory Domain
    InventoryItem {
        uuid id PK
        string asset_tag UK
        string asset_type
        string marque
        string modele
        string numero_serie
        string status
        uuid category_id FK
        uuid fournisseur_id FK
        uuid location_id FK
        datetime discovered_at
        datetime last_synced_at
        datetime created_at
        datetime updated_at
    }
    
    InventorySync {
        uuid id PK
        string sync_type
        string status
        datetime started_at
        datetime completed_at
        int total_items
        int processed_items
        int failed_items
        text error_message
        uuid synced_by_id FK
        datetime created_at
        datetime updated_at
    }
    
    %% Assignments Domain
    Assignment {
        uuid id PK
        uuid asset_id FK
        uuid assigned_to_id FK
        string assigned_to_type
        string assignment_type
        string status
        date start_date
        date end_date
        uuid location_id FK
        text purpose
        text notes
        uuid assigned_by_id FK
        datetime created_at
        datetime updated_at
    }
    
    AssignmentHistory {
        uuid id PK
        uuid assignment_id FK
        string change_type
        string old_status
        string new_status
        uuid old_assigned_to_id FK
        uuid new_assigned_to_id FK
        uuid changed_by_id FK
        text change_description
        json metadata
        datetime created_at
    }
    
    %% Maintenance Domain
    MaintenanceTicket {
        uuid id PK
        string ticket_number UK
        uuid asset_id FK
        string category
        string title
        text description
        string status
        string priority
        uuid assigned_to_id FK
        uuid reported_by_id FK
        uuid location_id FK
        decimal estimated_cost
        decimal actual_cost
        text resolution_notes
        datetime opened_at
        datetime assigned_at
        datetime resolved_at
        datetime closed_at
        date estimated_resolution_date
        datetime created_at
        datetime updated_at
    }
    
    MaintenanceHistory {
        uuid id PK
        uuid ticket_id FK
        string change_type
        string old_status
        string new_status
        string old_priority
        string new_priority
        uuid old_assigned_to_id FK
        uuid new_assigned_to_id FK
        uuid changed_by_id FK
        text change_description
        json metadata
        datetime created_at
    }
    
    %% Licenses Domain
    SoftwareLicense {
        uuid id PK
        string license_key UK
        string software_name
        string publisher
        string version
        string license_type
        string status
        int total_seats
        int used_seats
        date purchase_date
        date expiration_date
        date renewal_date
        decimal cost
        string currency
        string support_level
        text notes
        uuid purchased_by_id FK
        datetime created_at
        datetime updated_at
    }
    
    LicenseAllocation {
        uuid id PK
        uuid license_id FK
        uuid asset_id FK
        datetime allocated_at
        datetime deallocated_at
        uuid allocated_by_id FK
        uuid deallocated_by_id FK
        text notes
        datetime created_at
        datetime updated_at
    }
    
    %% Procurement Domain
    Supplier {
        uuid id PK
        string name
        string supplier_type
        string contact_person
        string email
        string phone
        text address
        string city
        string country
        string tax_id
        decimal rating
        boolean is_active
        text notes
        uuid created_by_id FK
        datetime created_at
        datetime updated_at
    }
    
    Contract {
        uuid id PK
        string contract_number UK
        uuid supplier_id FK
        string contract_type
        string status
        date start_date
        date end_date
        decimal value
        string currency
        text description
        text terms_and_conditions
        boolean renewal_option
        boolean auto_renew
        int notice_period_days
        uuid approved_by_id FK
        datetime approved_at
        text notes
        uuid created_by_id FK
        datetime created_at
        datetime updated_at
    }
    
    PurchaseOrder {
        uuid id PK
        string po_number UK
        uuid supplier_id FK
        uuid contract_id FK
        string status
        datetime order_date
        date expected_delivery_date
        date actual_delivery_date
        decimal total_amount
        string currency
        json items
        text billing_address
        text shipping_address
        string payment_terms
        text notes
        uuid requested_by_id FK
        uuid approved_by_id FK
        datetime approved_at
        datetime created_at
        datetime updated_at
    }
    
    Warranty {
        uuid id PK
        uuid asset_id FK
        string warranty_type
        string status
        date start_date
        date end_date
        string provider
        string contract_number
        text coverage_details
        text terms
        decimal deductible
        string currency
        text notes
        uuid created_by_id FK
        datetime created_at
        datetime updated_at
    }
    
    %% Events Domain
    AssetEvent {
        uuid id PK
        uuid asset_id FK
        string event_type
        string severity
        string title
        text description
        json event_data
        uuid user_id FK
        string correlation_id
        json metadata
        datetime created_at
        datetime updated_at
    }
    
    AssetTimeline {
        uuid id PK
        uuid asset_id UK,FK
        json event_ids
        text summary
        json metadata
        datetime created_at
        datetime updated_at
    }
    
    %% Notifications Domain
    Notification {
        uuid id PK
        uuid recipient_id FK
        json channels
        string status
        string priority
        string subject
        text message
        uuid template_id FK
        json template_data
        json metadata
        datetime sent_at
        datetime delivered_at
        datetime read_at
        text error_message
        int retry_count
        int max_retries
        datetime created_at
        datetime updated_at
    }
    
    NotificationTemplate {
        uuid id PK
        string name
        string code UK
        string channel
        string subject_template
        text message_template
        json variables
        boolean is_active
        text description
        uuid created_by_id FK
        datetime created_at
        datetime updated_at
    }
    
    %% Organizations Domain
    Ministry {
        uuid id PK
        string nom
        string code UK
        text adresse
        string telephone
        string email
        string ministre
        datetime created_at
        datetime updated_at
    }
    
    Direction {
        uuid id PK
        uuid ministry_id FK
        string nom
        string code
        uuid direction_parent_id FK
        string responsable
        string directeur
        decimal budget
        datetime created_at
        datetime updated_at
    }
    
    Service {
        uuid id PK
        uuid direction_id FK
        string nom
        string code
        string chef
        text description
        datetime created_at
        datetime updated_at
    }
    
    Office {
        uuid id PK
        uuid service_id FK
        string nom
        string code
        int capacite
        string telephone
        datetime created_at
        datetime updated_at
    }
    
    Location {
        uuid id PK
        uuid office_id FK
        string nom
        string batiment
        string etage
        string salle
        text adresse
        string code_postal
        string ville
        string coordonnees_gps
        datetime created_at
        datetime updated_at
    }
    
    %% Relationships
    Supplier ||--o{ Contract : "has"
    Supplier ||--o{ PurchaseOrder : "has"
    Contract ||--o{ PurchaseOrder : "governs"
    Ministry ||--o{ Direction : "has"
    Direction ||--o{ Direction : "has (sub)"
    Direction ||--o{ Service : "has"
    Service ||--o{ Office : "has"
    Office ||--o{ Location : "has"
    SoftwareLicense ||--o{ LicenseAllocation : "allocates"
```

## Table Descriptions

### Assets Tables

#### hardware_asset
Stores hardware asset information including computers, servers, printers, and network devices.

**Indexes**:
- PRIMARY KEY: id
- UNIQUE: asset_tag, numero_serie
- INDEX: status, category_id, ministry_id, direction_id, service_id

#### software_asset
Stores software asset information including applications, operating systems, and utilities.

**Indexes**:
- PRIMARY KEY: id
- UNIQUE: asset_tag
- INDEX: status, software_type

### Inventory Tables

#### inventory_item
Stores discovered inventory items before they are synced to the main asset registry.

**Indexes**:
- PRIMARY KEY: id
- UNIQUE: asset_tag
- INDEX: status, discovered_at

#### inventory_sync
Tracks inventory synchronization operations for audit and monitoring.

**Indexes**:
- PRIMARY KEY: id
- INDEX: sync_type, status, started_at

### Assignment Tables

#### assignment
Manages asset assignments to users or organizational units.

**Indexes**:
- PRIMARY KEY: id
- INDEX: asset_id, assigned_to_id, status, start_date, end_date

#### assignment_history
Tracks all changes to assignments for audit trail.

**Indexes**:
- PRIMARY KEY: id
- INDEX: assignment_id, change_type, created_at

### Maintenance Tables

#### maintenance_ticket
Manages maintenance tickets for asset repair and servicing.

**Indexes**:
- PRIMARY KEY: id
- UNIQUE: ticket_number
- INDEX: asset_id, status, priority, assigned_to_id, opened_at

#### maintenance_history
Tracks all changes to maintenance tickets.

**Indexes**:
- PRIMARY KEY: id
- INDEX: ticket_id, change_type, created_at

### License Tables

#### software_license
Manages software licenses including seat allocations and expiration tracking.

**Indexes**:
- PRIMARY KEY: id
- UNIQUE: license_key
- INDEX: status, license_type, expiration_date

#### license_allocation
Tracks which assets are using which license seats.

**Indexes**:
- PRIMARY KEY: id
- INDEX: license_id, asset_id, allocated_at

### Procurement Tables

#### supplier
Manages supplier information for procurement.

**Indexes**:
- PRIMARY KEY: id
- INDEX: supplier_type, is_active, rating

#### contract
Manages procurement contracts with suppliers.

**Indexes**:
- PRIMARY KEY: id
- UNIQUE: contract_number
- INDEX: supplier_id, status, start_date, end_date

#### purchase_order
Manages purchase orders for procuring assets and services.

**Indexes**:
- PRIMARY KEY: id
- UNIQUE: po_number
- INDEX: supplier_id, contract_id, status, order_date

#### warranty
Manages warranty information for assets.

**Indexes**:
- PRIMARY KEY: id
- INDEX: asset_id, status, end_date

### Events Tables

#### asset_event
Stores all business events in the asset lifecycle.

**Indexes**:
- PRIMARY KEY: id
- INDEX: asset_id, event_type, severity, created_at, correlation_id

#### asset_timeline
Aggregates events for each asset to provide complete history.

**Indexes**:
- PRIMARY KEY: id
- UNIQUE: asset_id

### Notifications Tables

#### notification
Manages notifications sent to users.

**Indexes**:
- PRIMARY KEY: id
- INDEX: recipient_id, status, priority, created_at

#### notification_template
Manages notification templates for different notification types.

**Indexes**:
- PRIMARY KEY: id
- UNIQUE: code
- INDEX: channel, is_active

### Organization Tables

#### ministry
Top-level organizational unit representing ministries.

**Indexes**:
- PRIMARY KEY: id
- UNIQUE: code

#### direction
Directorate-level organizational units.

**Indexes**:
- PRIMARY KEY: id
- INDEX: ministry_id, direction_parent_id, code

#### service
Service/department-level organizational units.

**Indexes**:
- PRIMARY KEY: id
- INDEX: direction_id, code

#### office
Physical office spaces.

**Indexes**:
- PRIMARY KEY: id
- INDEX: service_id, code

#### location
Specific location details within offices.

**Indexes**:
- PRIMARY KEY: id
- INDEX: office_id

## Foreign Key Relationships

### Core Foreign Keys

- `assignment.asset_id` → `hardware_asset.id` / `software_asset.id`
- `maintenance_ticket.asset_id` → `hardware_asset.id` / `software_asset.id`
- `warranty.asset_id` → `hardware_asset.id` / `software_asset.id`
- `asset_event.asset_id` → `hardware_asset.id` / `software_asset.id`
- `asset_timeline.asset_id` → `hardware_asset.id` / `software_asset.id`
- `license_allocation.asset_id` → `hardware_asset.id` / `software_asset.id`
- `license_allocation.license_id` → `software_license.id`

### Procurement Foreign Keys

- `contract.supplier_id` → `supplier.id`
- `purchase_order.supplier_id` → `supplier.id`
- `purchase_order.contract_id` → `contract.id`

### Organization Foreign Keys

- `direction.ministry_id` → `ministry.id`
- `direction.direction_parent_id` → `direction.id` (self-reference)
- `service.direction_id` → `direction.id`
- `office.service_id` → `service.id`
- `location.office_id` → `office.id`

### Asset Organization Foreign Keys

- `hardware_asset.ministry_id` → `ministry.id`
- `hardware_asset.direction_id` → `direction.id`
- `hardware_asset.service_id` → `service.id`
- `hardware_asset.office_id` → `office.id`
- `hardware_asset.location_id` → `location.id`

## Data Integrity Constraints

### Unique Constraints
- `hardware_asset.asset_tag`
- `hardware_asset.numero_serie`
- `software_asset.asset_tag`
- `inventory_item.asset_tag`
- `maintenance_ticket.ticket_number`
- `software_license.license_key`
- `contract.contract_number`
- `purchase_order.po_number`
- `ministry.code`
- `asset_timeline.asset_id`

### Check Constraints
- `hardware_asset.total_seats >= 0`
- `assignment.end_date > assignment.start_date` (if both specified)
- `maintenance_ticket.estimated_cost >= 0`
- `software_license.used_seats <= software_license.total_seats`
- `contract.end_date > contract.start_date`
- `warranty.end_date > warranty.start_date`
- `supplier.rating BETWEEN 0 AND 5`

### Cascade Rules
- DELETE on `ministry` → CASCADE to `direction`
- DELETE on `direction` → CASCADE to `service`
- DELETE on `service` → CASCADE to `office`
- DELETE on `office` → CASCADE to `location`
- DELETE on `asset` → CASCADE to `asset_event`, `asset_timeline`
- DELETE on `assignment` → CASCADE to `assignment_history`
- DELETE on `maintenance_ticket` → CASCADE to `maintenance_history`

## Performance Considerations

### Indexing Strategy
- All foreign keys are indexed
- Frequently queried columns (status, type, dates) are indexed
- Unique constraints on natural keys (asset_tag, serial_number)
- Composite indexes on common query patterns (asset_id + status)

### Partitioning Considerations
- Consider partitioning `asset_event` by date for large volumes
- Consider partitioning `notification` by recipient_id for multi-tenant scenarios

### Caching Strategy
- Cache frequently accessed organizational hierarchy
- Cache asset timeline for dashboard queries
- Cache notification templates
