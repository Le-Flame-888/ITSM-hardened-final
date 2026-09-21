# Domain Model Documentation

This document describes the domain model for the IT Asset Management (ITAM) system following Domain-Driven Design principles.

## Overview

The ITAM system is organized into bounded contexts, each with its own domain model:

- **Assets**: Core asset entities (hardware, software)
- **Inventory**: Discovery, synchronization, Excel import/export
- **Assignments**: Asset assignment lifecycle
- **Maintenance**: Maintenance tickets and repair workflow
- **Licenses**: Software license management
- **Procurement**: Suppliers, contracts, purchase orders, warranty
- **Notifications**: Email and in-app notifications
- **Events**: Event-driven architecture
- **Organizations**: Hierarchical organization model

## Domain Entities

### Assets Domain

#### Asset (Abstract Aggregate Root)
**Purpose**: Base entity for all asset types

**Attributes**:
- `id`: UUID (primary key)
- `asset_type`: Enum (hardware, software, virtual_machine, ssl_certificate, cloud_resource, subscription)
- `status`: Enum (available, assigned, in_maintenance, retired, lost, stolen)
- `asset_tag`: String (unique identifier)
- `created_at`, `updated_at`: Timestamps

**Behaviors**:
- `validate()`: Validate asset data
- `retire()`: Mark asset as retired
- `can_be_assigned()`: Check if asset can be assigned
- `can_be_retired()`: Check if asset can be retired

#### HardwareAsset (Asset)
**Purpose**: Represents hardware assets (computers, servers, peripherals)

**Additional Attributes**:
- `hardware_type`: Enum (PC, SERVER, PRINTER, NETWORK_DEVICE, OTHER)
- `marque`: String (manufacturer)
- `modele`: String (model)
- `numero_serie`: String (serial number, unique)
- `category_id`: UUID (foreign key)
- `date_achat`: Date (purchase date)
- `fin_garantie`: Date (warranty end date)
- `specifications`: JSON (hardware specifications)
- `fournisseur_id`: UUID (supplier)
- `marche_bc`: String (purchase order reference)
- `ministry_id`, `direction_id`, `service_id`, `office_id`, `location_id`: UUID (organizational hierarchy)

#### SoftwareAsset (Asset)
**Purpose**: Represents software assets (applications, licenses)

**Additional Attributes**:
- `software_type`: Enum (APPLICATION, OPERATING_SYSTEM, DATABASE, UTILITY)
- `name`: String (software name)
- `version`: String (version)
- `publisher`: String (publisher)
- `license_key`: String (license key)
- `installation_date`: Date
- `expiration_date`: Date

### Inventory Domain

#### InventoryItem (Aggregate Root)
**Purpose**: Represents discovered inventory items

**Attributes**:
- `id`: UUID (primary key)
- `asset_tag`: String (unique identifier)
- `asset_type`: String
- `marque`, `modele`, `numero_serie`: String
- `status`: Enum (discovered, validated, synced, rejected)
- `category_id`, `fournisseur_id`, `location_id`: UUID
- `discovered_at`, `last_synced_at`: Timestamps

**Behaviors**:
- `mark_as_validated()`: Transition to validated status
- `mark_as_synced()`: Transition to synced status
- `mark_as_rejected()`: Transition to rejected status

#### InventorySync (Aggregate Root)
**Purpose**: Tracks inventory synchronization operations

**Attributes**:
- `id`: UUID (primary key)
- `sync_type`: Enum (MANUAL, AUTOMATIC, SCHEDULED)
- `status`: Enum (pending, in_progress, completed, failed)
- `started_at`, `completed_at`: Timestamps
- `total_items`, `processed_items`, `failed_items`: Integer
- `error_message`: Text
- `synced_by_id`: UUID

### Assignments Domain

#### Assignment (Aggregate Root)
**Purpose**: Manages asset assignment lifecycle

**Attributes**:
- `id`: UUID (primary key)
- `asset_id`: UUID (foreign key)
- `assigned_to_id`: UUID (user or organization)
- `assigned_to_type`: Enum (user, organization)
- `assignment_type`: Enum (permanent, temporary, loan)
- `status`: Enum (pending, active, suspended, returned, cancelled)
- `start_date`, `end_date`: Date
- `location_id`, `purpose`, `notes`: Text/String
- `assigned_by_id`: UUID

**Behaviors**:
- `activate()`: Activate assignment
- `suspend()`: Suspend assignment
- `resume()`: Resume suspended assignment
- `return_asset()`: Return asset
- `transfer()`: Transfer to another user
- `cancel()`: Cancel assignment

#### AssignmentHistory (Entity)
**Purpose**: Tracks assignment state changes

**Attributes**:
- `id`: UUID (primary key)
- `assignment_id`: UUID (foreign key)
- `change_type`: Enum (created, assigned, unassigned, started, etc.)
- `old_status`, `new_status`: String
- `old_assigned_to_id`, `new_assigned_to_id`: UUID
- `changed_by_id`: UUID
- `change_description`: Text
- `metadata`: JSON

### Maintenance Domain

#### MaintenanceTicket (Aggregate Root)
**Purpose**: Manages maintenance tickets and repair workflow

**Attributes**:
- `id`: UUID (primary key)
- `ticket_number`: String (unique)
- `asset_id`: UUID (foreign key)
- `category`: Enum (hardware, software, network, peripheral, other)
- `title`, `description`: Text
- `status`: Enum (open, in_progress, on_hold, resolved, closed, cancelled)
- `priority`: Enum (low, medium, high, critical, emergency)
- `assigned_to_id`, `reported_by_id`, `location_id`: UUID
- `estimated_cost`, `actual_cost`: Decimal
- `resolution_notes`: Text
- `opened_at`, `assigned_at`, `resolved_at`, `closed_at`: Timestamps
- `estimated_resolution_date`: Date

**Behaviors**:
- `assign()`: Assign to technician
- `start_progress()`: Mark as in progress
- `put_on_hold()`: Put on hold
- `resume()`: Resume from hold
- `resolve()`: Resolve ticket
- `close()`: Close ticket
- `cancel()`: Cancel ticket

#### MaintenanceHistory (Entity)
**Purpose**: Tracks maintenance ticket changes

**Attributes**:
- `id`: UUID (primary key)
- `ticket_id`: UUID (foreign key)
- `change_type`: Enum (created, assigned, started, resolved, etc.)
- `old_status`, `new_status`: String
- `old_priority`, `new_priority`: String
- `changed_by_id`: UUID
- `change_description`: Text
- `metadata`: JSON

### Licenses Domain

#### SoftwareLicense (Aggregate Root)
**Purpose**: Manages software licenses

**Attributes**:
- `id`: UUID (primary key)
- `license_key`: String (unique)
- `software_name`, `publisher`: String
- `version`: String
- `license_type`: Enum (perpetual, subscription, trial, oem, open_source, etc.)
- `status`: Enum (active, expired, suspended, revoked, pending)
- `total_seats`, `used_seats`: Integer
- `purchase_date`, `expiration_date`, `renewal_date`: Date
- `cost`: Decimal
- `currency`: String
- `support_level`, `notes`: Text
- `purchased_by_id`: UUID

**Behaviors**:
- `allocate_seat()`: Allocate license seat
- `deallocate_seat()`: Deallocate license seat
- `expire()`: Mark as expired
- `suspend()`: Suspend license
- `activate()`: Activate suspended license
- `revoke()`: Revoke license
- `renew()`: Renew license

#### LicenseAllocation (Entity)
**Purpose**: Tracks license seat allocations

**Attributes**:
- `id`: UUID (primary key)
- `license_id`, `asset_id`: UUID (foreign keys)
- `allocated_at`, `deallocated_at`: Timestamps
- `allocated_by_id`, `deallocated_by_id`: UUID
- `notes`: Text

**Behaviors**:
- `deallocate()`: Deallocate from asset
- `is_active()`: Check if allocation is active

### Procurement Domain

#### Supplier (Aggregate Root)
**Purpose**: Manages supplier information

**Attributes**:
- `id`: UUID (primary key)
- `name`: String
- `supplier_type`: Enum (hardware, software, services, mixed)
- `contact_person`, `email`, `phone`: String
- `address`, `city`, `country`: String
- `tax_id`: String
- `rating`: Decimal (0-5)
- `is_active`: Boolean
- `notes`: Text
- `created_by_id`: UUID

**Behaviors**:
- `activate()`, `deactivate()`: Toggle active status
- `update_rating()`: Update supplier rating
- `is_preferred()`: Check if rating >= 4

#### Contract (Aggregate Root)
**Purpose**: Manages procurement contracts

**Attributes**:
- `id`: UUID (primary key)
- `contract_number`: String (unique)
- `supplier_id`: UUID (foreign key)
- `contract_type`: Enum (purchase, service, maintenance, lease, support)
- `status`: Enum (draft, pending_approval, active, expired, terminated, renewed)
- `start_date`, `end_date`: Date
- `value`: Decimal
- `currency`: String
- `description`, `terms_and_conditions`: Text
- `renewal_option`, `auto_renew`: Boolean
- `notice_period_days`: Integer
- `approved_by_id`, `approved_at`: UUID/Timestamp
- `notes`, `created_by_id`: Text/UUID

**Behaviors**:
- `submit_for_approval()`: Submit for approval
- `approve()`: Approve contract
- `activate()`: Activate contract
- `expire()`: Mark as expired
- `terminate()`: Terminate contract
- `renew()`: Renew contract

#### PurchaseOrder (Aggregate Root)
**Purpose**: Manages purchase orders

**Attributes**:
- `id`: UUID (primary key)
- `po_number`: String (unique)
- `supplier_id`, `contract_id`: UUID (foreign keys)
- `status`: Enum (draft, submitted, approved, rejected, ordered, partially_received, received, cancelled)
- `order_date`, `expected_delivery_date`, `actual_delivery_date`: Timestamps/Date
- `total_amount`: Decimal
- `currency`: String
- `items`: JSON (line items)
- `billing_address`, `shipping_address`, `payment_terms`: Text
- `requested_by_id`, `approved_by_id`, `approved_at`: UUID/Timestamp
- `notes`: Text

**Behaviors**:
- `submit()`: Submit for approval
- `approve()`: Approve PO
- `reject()`: Reject PO
- `place_order()`: Place order with supplier
- `mark_partially_received()`: Mark as partially received
- `mark_received()`: Mark as fully received
- `cancel()`: Cancel PO

#### Warranty (Aggregate Root)
**Purpose**: Manages asset warranties

**Attributes**:
- `id`: UUID (primary key)
- `asset_id`: UUID (foreign key)
- `warranty_type`: Enum (standard, extended, manufacturer, third_party, on_site)
- `status`: Enum (active, expired, voided, claim_pending, claim_approved, claim_rejected)
- `start_date`, `end_date`: Date
- `provider`, `contract_number`: String
- `coverage_details`, `terms`: Text
- `deductible`: Decimal
- `currency`: String
- `notes`, `created_by_id`: Text/UUID

**Behaviors**:
- `expire()`: Mark as expired
- `void()`: Void warranty
- `submit_claim()`: Submit warranty claim
- `approve_claim()`: Approve claim
- `reject_claim()`: Reject claim

### Events Domain

#### AssetEvent (Entity)
**Purpose**: Represents a business event in asset lifecycle

**Attributes**:
- `id`: UUID (primary key)
- `asset_id`: UUID (foreign key)
- `event_type`: Enum (created, updated, assigned, transferred, returned, etc.)
- `severity`: Enum (info, low, medium, high, critical)
- `title`, `description`: Text
- `event_data`: JSON
- `user_id`: UUID
- `correlation_id`: String
- `metadata`: JSON
- `created_at`, `updated_at`: Timestamps

#### AssetTimeline (Aggregate Root)
**Purpose**: Aggregates events for complete asset history

**Attributes**:
- `id`: UUID (primary key)
- `asset_id`: UUID (unique, foreign key)
- `event_ids`: JSON (list of event IDs)
- `summary`: Text
- `metadata`: JSON
- `created_at`, `updated_at`: Timestamps

**Behaviors**:
- `add_event()`: Add event to timeline
- `remove_event()`: Remove event from timeline
- `update_summary()`: Update timeline summary

### Notifications Domain

#### Notification (Aggregate Root)
**Purpose**: Manages notifications to users

**Attributes**:
- `id`: UUID (primary key)
- `recipient_id`: UUID (foreign key)
- `channels`: JSON (list of channels)
- `status`: Enum (pending, sent, delivered, failed, read, archived)
- `priority`: Enum (low, normal, high, urgent, critical)
- `subject`, `message`: Text
- `template_id`: UUID (foreign key)
- `template_data`: JSON
- `metadata`: JSON
- `sent_at`, `delivered_at`, `read_at`: Timestamps
- `error_message`: Text
- `retry_count`, `max_retries`: Integer
- `created_at`, `updated_at`: Timestamps

**Behaviors**:
- `mark_as_sent()`, `mark_as_delivered()`, `mark_as_read()`: Status transitions
- `mark_as_failed()`: Mark as failed
- `archive()`: Archive notification
- `retry()`: Retry failed notification
- `add_channel()`: Add delivery channel

#### NotificationTemplate (Aggregate Root)
**Purpose**: Manages notification templates

**Attributes**:
- `id`: UUID (primary key)
- `name`: String
- `code`: String (unique)
- `channel`: Enum (email, in_app, sms, microsoft_teams, slack)
- `subject_template`, `message_template`: Text
- `variables`: JSON (template variables)
- `is_active`: Boolean
- `description`, `created_by_id`: Text/UUID
- `created_at`, `updated_at`: Timestamps

**Behaviors**:
- `render_subject()`: Render subject template
- `render_message()`: Render message template
- `activate()`, `deactivate()`: Toggle active status

### Organizations Domain

#### Ministry (Entity)
**Purpose**: Top-level organizational unit

**Attributes**:
- `id`: UUID (primary key)
- `nom`: String (name)
- `code`: String (unique code)
- `adresse`, `telephone`, `email`: String
- `ministre`: String (minister name)
- `created_at`, `updated_at`: Timestamps

#### Direction (Entity)
**Purpose**: Directorate level

**Attributes**:
- `id`: UUID (primary key)
- `ministry_id`: UUID (foreign key)
- `nom`, `code`: String
- `direction_parent_id`: UUID (self-reference for sub-directions)
- `responsable`, `directeur`: String
- `budget`: Decimal
- `created_at`, `updated_at`: Timestamps

**Behaviors**:
- `is_sub_direction()`: Check if has parent

#### Service (Entity)
**Purpose**: Service/department level

**Attributes**:
- `id`: UUID (primary key)
- `direction_id`: UUID (foreign key)
- `nom`, `code`: String
- `chef`: String (service head)
- `description`: Text
- `created_at`, `updated_at`: Timestamps

#### Office (Entity)
**Purpose**: Physical office space

**Attributes**:
- `id`: UUID (primary key)
- `service_id`: UUID (foreign key)
- `nom`, `code`: String
- `capacite`: Integer (capacity)
- `telephone`: String
- `created_at`, `updated_at`: Timestamps

#### Location (Entity)
**Purpose**: Specific location details

**Attributes**:
- `id`: UUID (primary key)
- `office_id`: UUID (foreign key)
- `nom`: String
- `batiment`, `etage`, `salle`: String (building, floor, room)
- `adresse`, `code_postal`, `ville`: String
- `coordonnees_gps`: String (GPS coordinates)
- `created_at`, `updated_at`: Timestamps

**Behaviors**:
- `get_full_address()`: Get full address string
- `get_location_description()`: Get human-readable description

## Value Objects

### Enums

#### AssetType
- HARDWARE, SOFTWARE, VIRTUAL_MACHINE, SSL_CERTIFICATE, CLOUD_RESOURCE, SUBSCRIPTION

#### AssetStatus
- AVAILABLE, ASSIGNED, IN_MAINTENANCE, RETIRED, LOST, STOLEN

#### AssignmentStatus
- PENDING, ACTIVE, SUSPENDED, RETURNED, CANCELLED

#### AssignmentType
- PERMANENT, TEMPORARY, LOAN

#### TicketStatus
- OPEN, IN_PROGRESS, ON_HOLD, RESOLVED, CLOSED, CANCELLED

#### TicketPriority
- LOW, MEDIUM, HIGH, CRITICAL, EMERGENCY

#### LicenseType
- PERPETUAL, SUBSCRIPTION, TRIAL, OEM, OPEN_SOURCE, FREEMIUM, VOLUME, CONCURRENT

#### LicenseStatus
- ACTIVE, EXPIRED, SUSPENDED, REVOKED, PENDING

#### ContractStatus
- DRAFT, PENDING_APPROVAL, ACTIVE, EXPIRED, TERMINATED, RENEWED

#### POStatus
- DRAFT, SUBMITTED, APPROVED, REJECTED, ORDERED, PARTIALLY_RECEIVED, RECEIVED, CANCELLED

#### EventType
- CREATED, UPDATED, ASSIGNED, TRANSFERRED, RETURNED, MAINTENANCE_STARTED, MAINTENANCE_COMPLETED, WARRANTY_EXPIRED, LICENSE_EXPIRED, RETIRED, DELETED, STATUS_CHANGED, LOCATION_CHANGED

#### EventSeverity
- INFO, LOW, MEDIUM, HIGH, CRITICAL

#### NotificationChannel
- EMAIL, IN_APP, SMS, MICROSOFT_TEAMS, SLACK

#### NotificationStatus
- PENDING, SENT, DELIVERED, FAILED, READ, ARCHIVED

#### NotificationPriority
- LOW, NORMAL, HIGH, URGENT, CRITICAL

## Relationships

### Core Relationships

```
Asset (1) ---- (0..*) Assignment
Asset (1) ---- (0..*) MaintenanceTicket
Asset (1) ---- (0..*) Warranty
Asset (1) ---- (0..*) AssetEvent
Asset (1) ---- (1) AssetTimeline

SoftwareLicense (1) ---- (0..*) LicenseAllocation
LicenseAllocation (1) ---- (1) Asset

Supplier (1) ---- (0..*) Contract
Supplier (1) ---- (0..*) PurchaseOrder

Contract (1) ---- (0..*) PurchaseOrder

Ministry (1) ---- (0..*) Direction
Direction (1) ---- (0..*) Direction (self-reference)
Direction (1) ---- (0..*) Service
Service (1) ---- (0..*) Office
Office (1) ---- (0..*) Location
```

### Organizational Hierarchy

```
Ministry
  └── Direction
      └── Direction (sub-direction)
          └── Service
              └── Office
                  └── Location
```

## Aggregates

### Asset Aggregate
- Root: Asset (HardwareAsset, SoftwareAsset)
- Entities: None (simple aggregate)

### Inventory Aggregate
- Root: InventoryItem
- Entities: None

### Assignment Aggregate
- Root: Assignment
- Entities: AssignmentHistory

### Maintenance Aggregate
- Root: MaintenanceTicket
- Entities: MaintenanceHistory

### License Aggregate
- Root: SoftwareLicense
- Entities: LicenseAllocation

### Procurement Aggregates
- Root: Supplier
- Root: Contract
- Root: PurchaseOrder
- Root: Warranty

### Event Aggregate
- Root: AssetTimeline
- Entities: AssetEvent (referenced)

### Notification Aggregate
- Root: Notification
- Root: NotificationTemplate

### Organization Aggregates
- Root: Ministry
- Root: Direction
- Root: Service
- Root: Office
- Root: Location

## Invariants

### Asset Invariants
- Asset tag must be unique
- Serial number must be unique
- Status transitions must follow valid state machine
- Cannot assign retired assets

### Assignment Invariants
- Asset cannot have multiple active assignments
- Assignment end date must be after start date (if specified)
- Temporary assignments must have end date

### Maintenance Invariants
- Ticket status transitions must follow valid state machine
- Cannot resolve open tickets without resolution notes
- Cannot cancel completed tickets

### License Invariants
- Used seats cannot exceed total seats
- Cannot allocate seats for expired licenses
- Cannot allocate seats for suspended licenses

### Contract Invariants
- Contract end date must be after start date
- Cannot renew contracts without renewal option
- Cannot terminate expired contracts

### Warranty Invariants
- Warranty end date must be after start date
- Cannot submit claims for expired warranties
- Cannot submit claims for voided warranties
