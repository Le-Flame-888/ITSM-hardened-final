# ADR-007: Refactor Authentication App to Identity Domain

## Status
Accepted

## Context
The current `authentication` app contains user authentication logic, but it's named in a way that suggests it only handles authentication. In Domain-Driven Design, this domain should be called "Identity" as it encompasses:

- User identity and profiles
- Authentication (login, logout, MFA)
- Authorization (roles, permissions)
- User management

The current naming is inconsistent with DDD terminology and doesn't reflect the full scope of the domain. Additionally, the current implementation has some limitations:

1. **Mixed Responsibilities**: Authentication logic is mixed with user profile management
2. **Limited Role System**: Roles are hardcoded in the model
3. **No Permission Granularity**: Permissions are coarse-grained
4. **No Identity Provider Support**: Cannot integrate with external identity providers (future requirement)

## Decision
We will refactor the `authentication` app to the `identity` domain. This is primarily a naming and structural refactoring to align with DDD principles, while preserving all existing functionality and maintaining backward compatibility.

### Refactoring Strategy

#### 1. Rename App
- Create new `identity` app
- Move all code from `authentication` to `identity`
- Update all imports and references
- Keep `authentication` as a deprecated alias during transition period

#### 2. Restructure Domain
```
identity/
├── domain/
│   ├── entities/
│   │   ├── user.py              # User entity
│   │   ├── role.py              # Role entity
│   │   └── permission.py        # Permission entity
│   ├── value_objects/
│   │   ├── email.py             # Email value object
│   │   └── mfa_secret.py         # MFA secret value object
│   └── repositories/
│       ├── user_repository.py   # User repository interface
│       └── role_repository.py   # Role repository interface
├── application/
│   ├── services/
│   │   ├── authentication_service.py    # Login, logout, MFA
│   │   ├── authorization_service.py     # Role and permission checks
│   │   └── user_management_service.py  # User CRUD operations
│   └── commands/
│       ├── login_command.py
│       ├── logout_command.py
│       ├── create_user_command.py
│       └── update_user_command.py
├── infrastructure/
│   ├── repositories/
│   │   └── django_user_repository.py    # Django ORM implementation
│   └── mfa/
│       └── totp_provider.py             # TOTP implementation
├── interfaces/
│   ├── serializers/
│   │   ├── user_serializer.py
│   │   └── auth_serializer.py
│   └── views/
│       ├── auth_views.py
│       └── user_views.py
├── models.py                    # Django models (will be refactored to use domain entities)
└── migrations/
```

#### 3. Enhanced Models

##### User Entity (Enhanced)
```python
class User(AbstractUser):
    """User identity entity"""
    
    class Role(models.TextChoices):
        SUPER_ADMIN = 'super_admin', 'Super Administrateur'
        IT_ADMIN = 'it_admin', 'Administrateur IT'
        IT_OPERATOR = 'it_operator', 'Opérateur IT'
        SERVICE_MANAGER = 'service_manager', 'Chef de service'
        AUDITOR = 'auditor', 'Auditeur'
        EMPLOYEE = 'employee', 'Employé'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=150, unique=True, blank=True, null=True)
    email = models.EmailField(unique=True, verbose_name="Adresse email")
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom']
    
    # Profile information
    nom = models.CharField(max_length=100, verbose_name="Nom")
    prenom = models.CharField(max_length=100, verbose_name="Prénom")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.EMPLOYEE)
    
    # Organizational assignment
    ministry = models.ForeignKey('organizations.Ministry', on_delete=models.SET_NULL, null=True)
    direction = models.ForeignKey('organizations.Direction', on_delete=models.SET_NULL, null=True)
    service = models.ForeignKey('organizations.Service', on_delete=models.SET_NULL, null=True)
    office = models.ForeignKey('organizations.Office', on_delete=models.SET_NULL, null=True)
    
    # MFA configuration
    mfa_enabled = models.BooleanField(default=False)
    mfa_secret = models.CharField(max_length=32, blank=True, null=True)
    mfa_backup_codes = models.JSONField(blank=True, null=True)
    
    # Notification preferences
    email_notifications = models.BooleanField(default=True)
    warranty_alerts = models.BooleanField(default=True)
    licence_alerts = models.BooleanField(default=True)
    audit_alerts = models.BooleanField(default=False)
    
    # Account status
    is_active = models.BooleanField(default=True)
    is_locked = models.BooleanField(default=False)
    failed_login_attempts = models.PositiveIntegerField(default=0)
    last_login = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects = CustomUserManager()
```

##### Role Entity (New)
```python
class Role(models.Model):
    """Role entity for RBAC"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_system_role = models.BooleanField(default=False)  # System roles cannot be deleted
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
```

##### Permission Entity (Enhanced)
```python
class Permission(models.Model):
    """Permission entity for fine-grained access control"""
    
    class Resource(models.TextChoices):
        ASSET = 'asset', 'Asset'
        USER = 'user', 'User'
        DASHBOARD = 'dashboard', 'Dashboard'
        AUDIT = 'audit', 'Audit'
        REPORT = 'report', 'Report'
        ASSIGNMENT = 'assignment', 'Assignment'
        MAINTENANCE = 'maintenance', 'Maintenance'
        PROCUREMENT = 'procurement', 'Procurement'
    
    class Action(models.TextChoices):
        CREATE = 'create', 'Create'
        READ = 'read', 'Read'
        UPDATE = 'update', 'Update'
        DELETE = 'delete', 'Delete'
        APPROVE = 'approve', 'Approve'
        EXPORT = 'export', 'Export'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=100, unique=True)
    resource = models.CharField(max_length=50, choices=Resource.choices)
    action = models.CharField(max_length=20, choices=Action.choices)
    description = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['resource', 'action']
    
    def __str__(self):
        return f"{self.get_action_display()} {self.get_resource_display()}"
```

##### RolePermission Entity (Enhanced)
```python
class RolePermission(models.Model):
    """Many-to-many relationship between roles and permissions"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='permissions')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name='roles')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['role', 'permission']
    
    def __str__(self):
        return f"{self.role} - {self.permission}"
```

#### 4. Service Layer

##### AuthenticationService
```python
class AuthenticationService:
    """Handles authentication operations"""
    
    def __init__(self, user_repository, mfa_provider):
        self.user_repository = user_repository
        self.mfa_provider = mfa_provider
    
    def login(self, email: str, password: str, mfa_token: str = None) -> AuthResult:
        """Authenticate user with optional MFA"""
        user = self.user_repository.get_by_email(email)
        
        if not user or not user.check_password(password):
            self._handle_failed_login(user)
            raise AuthenticationFailed("Invalid credentials")
        
        if user.mfa_enabled and not self.mfa_provider.verify(user, mfa_token):
            raise AuthenticationFailed("Invalid MFA token")
        
        self._handle_successful_login(user)
        return AuthResult(user=user, tokens=self._generate_tokens(user))
    
    def logout(self, refresh_token: str) -> None:
        """Logout user and blacklist token"""
        token = RefreshToken(refresh_token)
        token.blacklist()
```

##### AuthorizationService
```python
class AuthorizationService:
    """Handles authorization checks"""
    
    def __init__(self, user_repository, permission_repository):
        self.user_repository = user_repository
        self.permission_repository = permission_repository
    
    def has_permission(self, user: User, resource: str, action: str) -> bool:
        """Check if user has permission for resource/action"""
        if user.is_superuser:
            return True
        
        user_permissions = self.permission_repository.get_by_user(user)
        required_permission = f"{action}_{resource}"
        return required_permission in user_permissions
    
    def has_role(self, user: User, role: str) -> bool:
        """Check if user has specific role"""
        return user.role == role
```

#### 5. Backward Compatibility

To ensure backward compatibility during the transition:

```python
# In authentication/__init__.py (deprecated module)
from identity.models import User as CustomUser
from identity.services import AuthenticationService
from identity.serializers import UserSerializer

# Deprecation warning
import warnings
warnings.warn(
    "The 'authentication' module is deprecated. Use 'identity' instead.",
    DeprecationWarning,
    stacklevel=2
)
```

### Migration Strategy
1. Create new `identity` app with domain structure
2. Move all models from `authentication` to `identity`
3. Update Django settings to use `identity` instead of `authentication`
4. Create database migration to rename tables if needed
5. Update all imports throughout the codebase
6. Keep `authentication` as a deprecated alias module
7. Update API documentation
8. Remove `authentication` app after transition period

## Consequences
### Positive
- **Better Naming**: Aligns with DDD terminology
- **Clearer Structure**: Domain boundaries are explicit
- **Enhanced Features**: Improved role and permission system
- **Service Layer**: Business logic separated from Django models
- **Future-Ready**: Can integrate with external identity providers
- **Testability**: Services can be tested independently

### Negative
- **Migration Effort**: Requires updating all imports and references
- **Temporary Confusion**: Two app names during transition period
- **Breaking Changes**: API consumers may need updates
- **Documentation Updates**: All documentation must be updated

### Mitigation Strategies
- Use deprecation warnings for old imports
- Maintain backward-compatible API endpoints
- Provide clear migration guide
- Update all documentation before deprecating old module
- Use feature flags to control transition

## Alternatives Considered
1. **Keep authentication app name**: Rejected as it doesn't reflect domain scope
2. **Create separate auth and identity apps**: Rejected as they're the same domain
3. **Use third-party identity provider**: Rejected as current requirements don't justify it

## References
- Domain-Driven Design: Bounded Contexts
- Identity and Access Management Patterns
- Django App Refactoring Best Practices
