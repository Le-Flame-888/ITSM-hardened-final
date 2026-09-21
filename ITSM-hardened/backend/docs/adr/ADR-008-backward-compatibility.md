# ADR-008: Backward Compatibility Strategy

## Status
Accepted

## Context
This refactoring involves significant changes to the codebase structure, models, and API endpoints. The system is currently in production and has active users who depend on existing API endpoints. Breaking changes would cause immediate disruption to:

- Frontend applications consuming the API
- Third-party integrations (if any)
- Existing user workflows
- Mobile applications (if any)

The constraints explicitly state:
- Do not break existing API
- Keep existing models working
- Keep existing authentication
- Keep existing security features
- Perform incremental refactoring

## Decision
We will implement a comprehensive backward compatibility strategy that allows the new architecture to coexist with the old one during a transition period, after which legacy endpoints can be deprecated.

### Compatibility Layers

#### 1. Model Compatibility

##### Legacy Model Aliases
```python
# In assets/models.py (legacy compatibility)
from assets.domain.models import HardwareAsset, SoftwareAsset

# Legacy alias for backward compatibility
class Actif(HardwareAsset):
    """Legacy alias for HardwareAsset - DO NOT USE IN NEW CODE"""
    
    class Meta:
        proxy = True
        verbose_name = "Actif informatique (legacy)"
        verbose_name_plural = "Actifs informatiques (legacy)"
    
    # Map old field names to new structure
    @property
    def type(self):
        return self.hardware_type
    
    @type.setter
    def type(self, value):
        self.hardware_type = value
```

##### Database View Migration
```python
# Migration to create a database view for legacy table access
from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [
        ('assets', '0001_initial'),
    ]
    
    operations = [
        migrations.RunSQL(
            "CREATE VIEW assets_actif_legacy AS SELECT * FROM assets_hardwareasset;"
        )
    ]
```

#### 2. API Endpoint Compatibility

##### Legacy URL Patterns
```python
# In config/urls.py
from django.urls import path
from assets.legacy_views import LegacyActifViewSet

# Legacy endpoints (deprecated but functional)
legacy_patterns = [
    path('actifs/', LegacyActifViewSet.as_view({'get': 'list', 'post': 'create'}), name='legacy_actif_list'),
    path('actifs/<pk>/', LegacyActifViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'}), name='legacy_actif_detail'),
]

# New endpoints
new_patterns = [
    path('assets/hardware/', HardwareAssetViewSet.as_view({'get': 'list', 'post': 'create'}), name='hardware_asset_list'),
    path('assets/hardware/<pk>/', HardwareAssetViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'}), name='hardware_asset_detail'),
]

# Combined with deprecation headers
urlpatterns = [
    path('api/v1/legacy/', include((legacy_patterns, 'legacy'))),
    path('api/v2/', include((new_patterns, 'v2'))),
]
```

##### Legacy ViewSet with Deprecation Headers
```python
from rest_framework import viewsets
from rest_framework.response import Response
from django.utils.deprecation import MiddlewareMixin

class DeprecationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        if '/api/v1/legacy/' in request.path:
            response['X-API-Deprecated'] = 'true'
            response['X-API-Sunset'] = '2026-12-31'
            response['X-API-Replacement'] = request.path.replace('/api/v1/legacy/', '/api/v2/')
        return response

class LegacyActifViewSet(viewsets.ModelViewSet):
    """Legacy ViewSet for backward compatibility - DEPRECATED"""
    
    queryset = HardwareAsset.objects.all()
    serializer_class = LegacyActifSerializer
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        response.data['_meta'] = {
            'deprecated': True,
            'sunset_date': '2026-12-31',
            'replacement_endpoint': '/api/v2/assets/hardware/',
            'migration_guide': 'https://docs.example.com/migration-guide'
        }
        return response
```

##### Legacy Serializer
```python
from rest_framework import serializers
from assets.domain.models import HardwareAsset

class LegacyActifSerializer(serializers.ModelSerializer):
    """Legacy serializer maintaining old field names"""
    
    # Map old field names to new model fields
    type = serializers.CharField(source='hardware_type', required=False)
    
    class Meta:
        model = HardwareAsset
        fields = [
            'id', 'asset_tag', 'designation', 'type', 'marque', 'modele',
            'numero_serie', 'numero_inventaire', 'statut', 'date_achat',
            'fin_garantie', 'localisation', 'direction', 'affectation_1',
            'affectation_2', 'affectation_3', 'entite', 'origine',
            'fournisseur', 'marche_bc', 'notes', 'created_by', 'created_at', 'updated_at'
        ]
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Add deprecation warning
        data['_deprecated'] = True
        data['_use_new_endpoint'] = '/api/v2/assets/hardware/'
        return data
```

#### 3. Authentication Compatibility

```python
# In identity/models.py
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    """New User model"""
    pass

# In authentication/models.py (legacy compatibility)
from identity.models import User as CustomUser

# Create alias for backward compatibility
User = CustomUser

# Deprecation warning
import warnings
warnings.warn(
    "Importing from 'authentication.models' is deprecated. Use 'identity.models' instead.",
    DeprecationWarning,
    stacklevel=2
)
```

#### 4. Gradual Migration Strategy

##### Phase 1: Foundation (Weeks 1-4)
- Create new domain structure alongside old structure
- Implement new models without breaking existing ones
- Set up compatibility layers
- No breaking changes to existing APIs

##### Phase 2: Parallel Operation (Weeks 5-8)
- Implement new API endpoints alongside legacy ones
- Add deprecation headers to legacy endpoints
- Update frontend to use new endpoints gradually
- Monitor for issues

##### Phase 3: Migration (Weeks 9-12)
- Migrate data to new structure
- Update all internal code to use new structure
- Run comprehensive tests
- Document migration process

##### Phase 4: Deprecation (Weeks 13-16)
- Announce deprecation timeline to API consumers
- Provide migration guide and support
- Monitor legacy endpoint usage
- Plan removal date

##### Phase 5: Removal (After 6 months)
- Remove legacy endpoints
- Remove compatibility layers
- Clean up deprecated code
- Update documentation

### Testing Strategy

##### Compatibility Tests
```python
# tests/test_backward_compatibility.py
from django.test import TestCase
from rest_framework.test import APIClient

class BackwardCompatibilityTests(TestCase):
    def test_legacy_endpoint_still_works(self):
        """Test that legacy endpoints still function"""
        client = APIClient()
        response = client.get('/api/v1/legacy/actifs/')
        self.assertEqual(response.status_code, 200)
    
    def test_legacy_serializer_mapping(self):
        """Test that legacy serializer maps fields correctly"""
        asset = HardwareAsset.objects.create(hardware_type='PC', marque='Dell', modele='Latitude')
        serializer = LegacyActifSerializer(asset)
        self.assertEqual(serializer.data['type'], 'PC')
    
    def test_deprecation_headers_present(self):
        """Test that deprecation headers are present"""
        client = APIClient()
        response = client.get('/api/v1/legacy/actifs/')
        self.assertTrue(response.has_header('X-API-Deprecated'))
        self.assertTrue(response.has_header('X-API-Sunset'))
```

### Monitoring and Metrics

##### Usage Monitoring
```python
# middleware/usage_monitoring.py
class LegacyEndpointMonitoring:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        if '/api/v1/legacy/' in request.path:
            # Log legacy endpoint usage
            LegacyEndpointUsage.objects.create(
                endpoint=request.path,
                user=request.user if request.user.is_authenticated else None,
                timestamp=timezone.now()
            )
        return self.get_response(request)
```

### Communication Plan

1. **Internal Team**: Document changes in internal wiki
2. **API Consumers**: Send notification emails with migration guide
3. **Documentation**: Update API documentation with deprecation notices
4. **Support**: Provide support during transition period

## Consequences
### Positive
- **Zero Downtime**: No breaking changes during transition
- **Gradual Migration**: Consumers can migrate at their own pace
- **Risk Mitigation**: Can rollback if issues arise
- **Monitoring**: Can track migration progress
- **User Experience**: No disruption to end users

### Negative
- **Code Complexity**: Temporary increase in code complexity
- **Maintenance Burden**: Need to maintain two codebases temporarily
- **Longer Timeline**: Extends overall refactoring timeline
- **Testing Overhead**: Need to test both old and new implementations

### Mitigation Strategies
- Set clear timeline for deprecation
- Monitor legacy endpoint usage to identify stragglers
- Provide excellent documentation and support
- Automate testing of compatibility layers
- Plan for cleanup after transition

## Alternatives Considered
1. **Big Bang Migration**: Rejected due to high risk of disruption
2. **No Compatibility Layer**: Rejected as it would break existing consumers
3. **Feature Flags**: Considered but API versioning is more appropriate

## References
- API Versioning Best Practices
- Backward Compatibility Patterns
- Gradual Migration Strategies
