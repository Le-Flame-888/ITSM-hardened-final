from rest_framework import permissions

class IsSuperAdmin(permissions.BasePermission):
    """Allows access only to Super Administrators."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'super_admin'


class IsITAdmin(permissions.BasePermission):
    """Allows access only to IT Administrators."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'it_admin'


class IsAdminUser(permissions.BasePermission):
    """Allows access only to Super Administrators and IT Administrators."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in ['super_admin', 'it_admin']


class IsITOperator(permissions.BasePermission):
    """Allows access only to IT Operators."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'it_operator'


class IsServiceManager(permissions.BasePermission):
    """Allows access only to Service Managers."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'service_manager'


class IsAuditor(permissions.BasePermission):
    """Allows access only to Auditors (read-only)."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'auditor'


class IsEmployee(permissions.BasePermission):
    """Allows access only to Employees."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'employee'


# Legacy permission classes for backward compatibility
class IsAdminDSI(IsSuperAdmin):
    """Legacy: Allows access only to DSI Administrators."""
    pass


class IsChefService(IsServiceManager):
    """Legacy: Allows access only to Service Chiefs."""
    pass


class IsAgent(IsITOperator):
    """Legacy: Allows access only to Entry Agents."""
    pass


class IsAuditeur(IsAuditor):
    """Legacy: Allows access only to Auditors (read-only)."""
    pass


class RoleBasedPermission(permissions.BasePermission):
    """
    Granular permission checking based on HTTP methods and roles.
    - super_admin: Full Access (CRUD)
    - it_admin: Full Access (CRUD)
    - it_operator:
      - Read assets.
      - Create assets.
      - Cannot delete, update, assign or reform.
    - service_manager:
      - Read/Create/Update assets, attributions for their direction.
      - Cannot delete anything.
    - auditor:
      - Read-only on all data. No mutations.
    - employee:
      - Read-only on assets of their direction.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        role = request.user.role

        # Super Admin and IT Admin can do anything
        if role in ['super_admin', 'it_admin']:
            return True

        # Auditor can only perform safe methods (GET, HEAD, OPTIONS)
        if role == 'auditor':
            return request.method in permissions.SAFE_METHODS

        # IT Operator:
        # - Can read (SAFE_METHODS)
        # - Can create assets (POST /actifs/)
        # - Cannot update, delete, assign, or reform
        if role == 'it_operator':
            if request.method in permissions.SAFE_METHODS:
                return True
            # Allow creation if the view is asset creation
            if request.method == 'POST':
                view_name = view.__class__.__name__
                # Allow POST on ActifViewSet, deny other POSTs
                return view_name == 'ActifViewSet'
            return False

        # Service Manager:
        # - Can read (SAFE_METHODS)
        # - Can create/update assets and attributions (POST, PUT, PATCH)
        # - Cannot delete (DELETE)
        if role == 'service_manager':
            if request.method == 'DELETE':
                return False
            # Check views: Service Manager cannot manage users
            view_name = view.__class__.__name__
            if view_name == 'CustomUserViewSet' or view_name == 'AuditLogViewSet':
                # Service Manager cannot manage users or view detailed audit logs (unless allowed)
                return request.method in permissions.SAFE_METHODS
            return True

        # Employee:
        # - Can only read (SAFE_METHODS)
        if role == 'employee':
            return request.method in permissions.SAFE_METHODS

        return False

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False

        role = request.user.role

        # Super Admin and IT Admin have full access to all objects
        if role in ['super_admin', 'it_admin']:
            return True

        # Auditor has read-only access to all objects
        if role == 'auditor':
            return request.method in permissions.SAFE_METHODS

        # For IT Operator, Service Manager, and Employee, check direction alignment
        # Service Manager: sees / edits only assets / attributions of their direction
        # IT Operator: sees only assets of their direction
        # Employee: sees only assets of their direction
        user_direction = request.user.direction

        # If user does not have a direction, they cannot access direction-specific objects
        if not user_direction:
            return False

        # Determine object direction
        obj_direction = None
        if hasattr(obj, 'direction'):
            obj_direction = obj.direction
        elif hasattr(obj, 'actif') and hasattr(obj.actif, 'direction'):
            obj_direction = obj.actif.direction
        elif hasattr(obj, 'user') and hasattr(obj.user, 'direction'):
            obj_direction = obj.user.direction
        elif hasattr(obj, 'direction_id'):
            obj_direction = obj.direction

        # Enforce direction boundaries (OWASP A01)
        if obj_direction and obj_direction != user_direction:
            return False

        return True
