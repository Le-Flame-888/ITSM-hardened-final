# DDD Modular Monolith Folder Structure

## Overview
This document describes the new folder structure for the SIGAI IT Asset Management platform following Domain-Driven Design (DDD) principles and Clean Architecture.

## Target Structure

```
backend/
├── core/                                    # Shared Kernel
│   ├── __init__.py
│   ├── domain/                              # Base domain elements
│   │   ├── __init__.py
│   │   ├── entities.py                      # Base entity classes
│   │   ├── value_objects.py                 # Base value object classes
│   │   ├── events.py                        # Base event classes
│   │   ├── exceptions.py                    # Domain exceptions
│   │   └── types.py                         # Common type definitions
│   ├── infrastructure/                      # Shared infrastructure
│   │   ├── __init__.py
│   │   ├── persistence/                    # Base repository interfaces
│   │   │   ├── __init__.py
│   │   │   ├── base_repository.py
│   │   │   └── unit_of_work.py
│   │   ├── events/                          # Event bus and handlers
│   │   │   ├── __init__.py
│   │   │   ├── event_bus.py
│   │   │   └── event_dispatcher.py
│   │   ├── security/                        # Security utilities
│   │   │   ├── __init__.py
│   │   │   ├── encryption.py
│   │   │   └── hashing.py
│   │   └── logging/                        # Logging utilities
│   │       ├── __init__.py
│   │       └── domain_logger.py
│   └── application/                         # Common application services
│       ├── __init__.py
│       ├── commands/                        # Base command classes
│       │   ├── __init__.py
│       │   └── base_command.py
│       ├── queries/                         # Base query classes
│       │   ├── __init__.py
│       │   └── base_query.py
│       └── dto/                             # Data transfer objects
│           ├── __init__.py
│           └── base_dto.py
│
├── identity/                                # Identity and Access Management Domain
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/                              # Domain layer
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── user.py                      # User entity
│   │   │   ├── role.py                      # Role entity
│   │   │   └── permission.py                # Permission entity
│   │   ├── value_objects/
│   │   │   ├── __init__.py
│   │   │   ├── email.py                     # Email value object
│   │   │   ├── password.py                  # Password value object
│   │   │   └── mfa_secret.py                # MFA secret value object
│   │   ├── events/
│   │   │   ├── __init__.py
│   │   │   ├── user_created.py
│   │   │   ├── user_updated.py
│   │   │   ├── user_logged_in.py
│   │   │   └── user_locked.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   ├── user_repository.py          # User repository interface
│   │   │   ├── role_repository.py          # Role repository interface
│   │   │   └── permission_repository.py    # Permission repository interface
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── authentication_service.py    # Authentication logic
│   │       ├── authorization_service.py     # Authorization logic
│   │       └── user_management_service.py  # User management logic
│   ├── application/                         # Application layer
│   │   ├── __init__.py
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── login_command.py
│   │   │   ├── logout_command.py
│   │   │   ├── create_user_command.py
│   │   │   ├── update_user_command.py
│   │   │   ├── delete_user_command.py
│   │   │   └── enable_mfa_command.py
│   │   ├── queries/
│   │   │   ├── __init__.py
│   │   │   ├── get_user_query.py
│   │   │   ├── list_users_query.py
│   │   │   └── get_permissions_query.py
│   │   └── handlers/
│   │       ├── __init__.py
│   │       ├── login_handler.py
│   │       ├── create_user_handler.py
│   │       └── get_user_handler.py
│   ├── infrastructure/                      # Infrastructure layer
│   │   ├── __init__.py
│   │   ├── models.py                        # Django ORM models
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   ├── django_user_repository.py   # Django implementation
│   │   │   └── django_role_repository.py
│   │   ├── mfa/
│   │   │   ├── __init__.py
│   │   │   └── totp_provider.py
│   │   └── migrations/
│   ├── interfaces/                          # Interface layer
│   │   ├── __init__.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   ├── user_serializer.py
│   │   │   ├── role_serializer.py
│   │   │   ├── permission_serializer.py
│   │   │   └── auth_serializer.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   ├── auth_views.py
│   │   │   ├── user_views.py
│   │   │   └── role_views.py
│   │   ├── permissions.py
│   │   └── urls.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── domain/
│   │   │   ├── __init__.py
│   │   │   ├── test_user.py
│   │   │   └── test_authentication_service.py
│   │   ├── application/
│   │   │   ├── __init__.py
│   │   │   └── test_login_handler.py
│   │   └── interfaces/
│   │       ├── __init__.py
│   │       └── test_auth_views.py
│   └── legacy/                              # Backward compatibility
│       ├── __init__.py
│       ├── models.py                        # Legacy model aliases
│       └── serializers.py                   # Legacy serializers
│
├── organizations/                           # Organizational Hierarchy Domain
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── ministry.py
│   │   │   ├── direction.py
│   │   │   ├── service.py
│   │   │   ├── office.py
│   │   │   └── location.py
│   │   ├── value_objects/
│   │   │   ├── __init__.py
│   │   │   └── organizational_path.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   ├── organization_repository.py
│   │   │   └── hierarchy_repository.py
│   │   └── services/
│   │       ├── __init__.py
│   │       └── hierarchy_service.py
│   ├── application/
│   │   ├── __init__.py
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── create_organization_command.py
│   │   │   └── update_hierarchy_command.py
│   │   └── queries/
│   │       ├── __init__.py
│   │       └── get_hierarchy_query.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repositories/
│   │   │   └── django_organization_repository.py
│   │   └── migrations/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   ├── ministry_serializer.py
│   │   │   ├── direction_serializer.py
│   │   │   └── location_serializer.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   └── organization_views.py
│   │   └── urls.py
│   └── tests/
│       ├── __init__.py
│       └── domain/
│           └── test_hierarchy.py
│
├── assets/                                  # Asset Domain Models Only
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── asset.py                     # Abstract base asset
│   │   │   ├── hardware_asset.py            # Hardware asset implementation
│   │   │   ├── software_asset.py            # Software asset implementation
│   │   │   ├── virtual_machine.py           # VM asset (future)
│   │   │   ├── ssl_certificate.py           # SSL certificate (future)
│   │   │   ├── cloud_resource.py            # Cloud resource (future)
│   │   │   └── subscription.py              # Subscription (future)
│   │   ├── value_objects/
│   │   │   ├── __init__.py
│   │   │   ├── asset_tag.py
│   │   │   ├── serial_number.py
│   │   │   └── specifications.py
│   │   ├── events/
│   │   │   ├── __init__.py
│   │   │   ├── asset_created.py
│   │   │   ├── asset_updated.py
│   │   │   ├── asset_assigned.py
│   │   │   └── asset_retired.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── asset_repository.py
│   │   └── services/
│   │       ├── __init__.py
│   │       └── asset_service.py
│   ├── application/
│   │   ├── __init__.py
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── create_asset_command.py
│   │   │   ├── update_asset_command.py
│   │   │   └── retire_asset_command.py
│   │   └── queries/
│   │       ├── __init__.py
│   │       ├── get_asset_query.py
│   │       └── search_assets_query.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repositories/
│   │   │   └── django_asset_repository.py
│   │   └── migrations/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   ├── asset_serializer.py
│   │   │   ├── hardware_asset_serializer.py
│   │   │   └── software_asset_serializer.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   └── asset_views.py
│   │   └── urls.py
│   ├── tests/
│   │   └── domain/
│   └── legacy/                              # Backward compatibility
│       ├── __init__.py
│       ├── models.py                        # Legacy Actif alias
│       └── serializers.py
│
├── inventory/                               # Inventory Management Domain
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── inventory_item.py
│   │   │   ├── inventory_sync.py
│   │   │   └── inventory_validation.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── inventory_repository.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── discovery_service.py
│   │       ├── sync_service.py
│   │       ├── import_service.py
│   │       ├── export_service.py
│   │       └── validation_service.py
│   ├── application/
│   │   ├── __init__.py
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── import_inventory_command.py
│   │   │   ├── sync_inventory_command.py
│   │   │   └── validate_inventory_command.py
│   │   └── queries/
│   │       ├── __init__.py
│   │       └── inventory_statistics_query.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repositories/
│   │   │   └── django_inventory_repository.py
│   │   └── migrations/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   └── inventory_serializer.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   └── inventory_views.py
│   │   └── urls.py
│   └── tests/
│
├── assignments/                             # Asset Assignment Lifecycle Domain
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── assignment.py
│   │   │   ├── assignment_history.py
│   │   │   └── assignment_template.py
│   │   ├── events/
│   │   │   ├── __init__.py
│   │   │   ├── asset_assigned.py
│   │   │   ├── asset_transferred.py
│   │   │   └── asset_returned.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── assignment_repository.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── assignment_service.py
│   │       ├── transfer_service.py
│   │       └── return_service.py
│   ├── application/
│   │   ├── __init__.py
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── assign_asset_command.py
│   │   │   ├── transfer_asset_command.py
│   │   │   └── return_asset_command.py
│   │   └── queries/
│   │       ├── __init__.py
│   │       └── assignment_history_query.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repositories/
│   │   │   └── django_assignment_repository.py
│   │   └── migrations/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   └── assignment_serializer.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   └── assignment_views.py
│   │   └── urls.py
│   ├── tests/
│   └── legacy/                              # Backward compatibility
│       ├── __init__.py
│       └── serializers.py                   # Legacy Attribution serializer
│
├── maintenance/                             # Maintenance Management Domain
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── maintenance_ticket.py
│   │   │   ├── maintenance_workflow.py
│   │   │   └── maintenance_technician.py
│   │   ├── events/
│   │   │   ├── __init__.py
│   │   │   ├── maintenance_started.py
│   │   │   └── maintenance_completed.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── maintenance_repository.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── ticket_service.py
│   │       ├── workflow_service.py
│   │       └── technician_service.py
│   ├── application/
│   │   ├── __init__.py
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── create_ticket_command.py
│   │   │   ├── start_maintenance_command.py
│   │   │   └── complete_maintenance_command.py
│   │   └── queries/
│   │       ├── __init__.py
│   │       └── maintenance_status_query.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repositories/
│   │   │   └── django_maintenance_repository.py
│   │   └── migrations/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   └── maintenance_serializer.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   └── maintenance_views.py
│   │   └── urls.py
│   └── tests/
│
├── licenses/                                # Software License Management Domain
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── software_license.py
│   │   │   ├── license_pool.py
│   │   │   └── license_allocation.py
│   │   ├── events/
│   │   │   ├── __init__.py
│   │   │   └── license_expired.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── license_repository.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── allocation_service.py
│   │       ├── expiration_service.py
│   │       └── compliance_service.py
│   ├── application/
│   │   ├── __init__.py
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── allocate_license_command.py
│   │   │   └── revoke_license_command.py
│   │   └── queries/
│   │       ├── __init__.py
│   │       └── license_compliance_query.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repositories/
│   │   │   └── django_license_repository.py
│   │   └── migrations/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   └── license_serializer.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   └── license_views.py
│   │   └── urls.py
│   ├── tests/
│   └── legacy/                              # Backward compatibility
│       ├── __init__.py
│       └── serializers.py                   # Legacy Licence serializer
│
├── procurement/                             # Procurement Management Domain
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── supplier.py
│   │   │   ├── contract.py
│   │   │   ├── purchase_order.py
│   │   │   └── warranty.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── procurement_repository.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── supplier_service.py
│   │       ├── contract_service.py
│   │       ├── purchase_order_service.py
│   │       └── warranty_service.py
│   ├── application/
│   │   ├── __init__.py
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── create_supplier_command.py
│   │   │   ├── create_contract_command.py
│   │   │   └── create_purchase_order_command.py
│   │   └── queries/
│   │       ├── __init__.py
│   │       └── procurement_status_query.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repositories/
│   │   │   └── django_procurement_repository.py
│   │   └── migrations/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   ├── supplier_serializer.py
│   │   │   ├── contract_serializer.py
│   │   │   └── purchase_order_serializer.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   └── procurement_views.py
│   │   └── urls.py
│   ├── tests/
│   └── legacy/                              # Backward compatibility
│       ├── __init__.py
│       └── serializers.py                   # Legacy Fournisseur/Contrat serializers
│
├── notifications/                           # Notification Management Domain
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── notification.py
│   │   │   ├── email_notification.py
│   │   │   ├── in_app_notification.py
│   │   │   └── notification_preference.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── notification_repository.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── email_service.py
│   │       ├── in_app_service.py
│   │       └── preference_service.py
│   ├── application/
│   │   ├── __init__.py
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── send_notification_command.py
│   │   │   └── update_preferences_command.py
│   │   └── queries/
│   │       ├── __init__.py
│   │       └── notification_history_query.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repositories/
│   │   │   └── django_notification_repository.py
│   │   ├── email/
│   │   │   ├── __init__.py
│   │   │   └── email_provider.py
│   │   └── migrations/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   └── notification_serializer.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   └── notification_views.py
│   │   └── urls.py
│   └── tests/
│
├── dashboard/                               # Dashboard Analytics Domain
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   └── dashboard_stat.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── dashboard_repository.py
│   │   └── services/
│   │       ├── __init__.py
│   │       └── analytics_service.py
│   ├── application/
│   │   ├── __init__.py
│   │   └── queries/
│   │       ├── __init__.py
│   │       ├── dashboard_query.py
│   │       ├── asset_statistics_query.py
│   │       ├── warranty_expiration_query.py
│   │       └── license_expiration_query.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repositories/
│   │   │   └── django_dashboard_repository.py
│   │   └── migrations/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   └── dashboard_views.py
│   │   └── urls.py
│   └── tests/
│
├── audit/                                   # Audit Logging (Cross-Cutting Concern)
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   └── audit_log.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── audit_repository.py
│   │   └── services/
│   │       ├── __init__.py
│   │       └── audit_service.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repositories/
│   │   │   └── django_audit_repository.py
│   │   └── migrations/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   └── audit_serializer.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   └── audit_views.py
│   │   └── urls.py
│   └── tests/
│
├── events/                                  # Event Store (Cross-Cutting Concern)
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── models.py                        # AssetEvent, AssetTimeline models
│   │   └── migrations/
│   └── interfaces/
│       ├── __init__.py
│       └── views/
│           ├── __init__.py
│           └── event_views.py
│
├── config/                                  # Django Configuration
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── development.py
│   │   ├── production.py
│   │   └── test.py
│   ├── urls.py
│   ├── wsgi.py
│   ├── asgi.py
│   ├── middleware.py
│   ├── ddos_middleware.py
│   ├── exceptions.py
│   ├── log_integrity.py
│   └── utils.py
│
├── docs/                                    # Documentation
│   ├── adr/                                 # Architecture Decision Records
│   │   ├── ADR-001-adopt-ddd-modular-monolith.md
│   │   ├── ADR-002-split-assets-module.md
│   │   ├── ADR-003-event-driven-architecture.md
│   │   ├── ADR-004-cqrs-lite-pattern.md
│   │   ├── ADR-005-asset-abstract-entity.md
│   │   ├── ADR-006-hierarchical-organization.md
│   │   ├── ADR-007-refactor-authentication-to-identity.md
│   │   └── ADR-008-backward-compatibility.md
│   ├── architecture/
│   │   ├── folder-structure.md
│   │   ├── domain-model.md
│   │   ├── er-diagram.md
│   │   └── uml-class-diagram.md
│   ├── api/
│   │   ├── authentication.md
│   │   ├── assets.md
│   │   ├── inventory.md
│   │   └── dashboard.md
│   └── migration/
│       └── guide.md
│
├── manage.py
├── requirements.txt
├── requirements-dev.txt
└── .env.example
```

## Key Principles

### 1. Domain Layer (domain/)
Contains the core business logic and domain models. This layer is independent of frameworks and infrastructure.

- **entities/**: Domain entities with business logic
- **value_objects/**: Immutable value objects
- **events/**: Domain events
- **repositories/**: Repository interfaces (not implementations)
- **services/**: Domain services for complex business logic

### 2. Application Layer (application/)
Orchestrates domain objects to perform use cases. Contains commands, queries, and handlers.

- **commands/**: Command objects (write operations)
- **queries/**: Query objects (read operations)
- **handlers/**: Command and query handlers
- **dto/**: Data transfer objects

### 3. Infrastructure Layer (infrastructure/)
Provides technical capabilities to support the domain and application layers.

- **models.py**: Django ORM models
- **repositories/**: Django repository implementations
- **migrations/**: Database migrations
- **email/**: Email providers
- **security/**: Security implementations

### 4. Interface Layer (interfaces/)
Handles communication with external systems (HTTP, CLI, etc.).

- **serializers/**: DRF serializers
- **views/**: DRF viewsets and views
- **urls.py**: URL routing
- **permissions.py**: Permission classes

### 5. Legacy Layer (legacy/)
Provides backward compatibility during the transition period. Will be removed after deprecation.

## Migration Strategy

### Phase 1: Foundation
- Create `core/` shared kernel
- Create new domain structure alongside existing apps
- Set up base classes and interfaces

### Phase 2: Domain Implementation
- Implement new domain models in each bounded context
- Create repository interfaces
- Implement domain services

### Phase 3: Application Layer
- Implement commands and queries
- Create command/query handlers
- Set up CQRS-lite pattern

### Phase 4: Infrastructure
- Implement Django ORM models
- Create repository implementations
- Generate database migrations

### Phase 5: Interface Layer
- Create serializers and viewsets
- Set up URL routing
- Implement backward compatibility layer

### Phase 6: Testing
- Write unit tests for domain logic
- Write integration tests for API endpoints
- Write backward compatibility tests

### Phase 7: Migration
- Migrate existing data to new structure
- Update frontend to use new endpoints
- Monitor legacy endpoint usage

### Phase 8: Cleanup
- Remove legacy code after deprecation period
- Update documentation
- Final cleanup

## Benefits

1. **Clear Separation of Concerns**: Each layer has a specific responsibility
2. **Testability**: Domain logic can be tested without infrastructure
3. **Flexibility**: Can swap implementations (e.g., different databases)
4. **Maintainability**: Easy to locate and modify code
5. **Scalability**: Can extract domains as microservices if needed
6. **Backward Compatibility**: Legacy layer ensures smooth transition
