"""
Unit tests for InventoryService
"""

import pytest
import uuid
from datetime import datetime
from inventory.domain.services.inventory_service import InventoryService
from inventory.domain.services.inventory_validation_service import InventoryValidationService
from inventory.domain.entities.inventory_item import InventoryItem
from inventory.domain.value_objects.inventory_status import InventoryStatus
from core.domain.exceptions import ValidationException


class MockInventoryRepository:
    """Mock repository for testing."""
    
    def __init__(self):
        self.items = {}
    
    def save(self, item: InventoryItem) -> InventoryItem:
        self.items[item.id] = item
        return item
    
    def find_by_id(self, id: uuid.UUID):
        return self.items.get(id)
    
    def find_by_asset_tag(self, asset_tag: str):
        return [item for item in self.items.values() if item.asset_tag == asset_tag]
    
    def find_by_status(self, status: str):
        return [item for item in self.items.values() if item.status == status]
    
    def find_all(self):
        return list(self.items.values())
    
    def count(self):
        return len(self.items)


class MockInventorySyncRepository:
    """Mock sync repository for testing."""
    
    def __init__(self):
        self.syncs = {}
    
    def save(self, sync):
        self.syncs[sync.id] = sync
        return sync


@pytest.fixture
def inventory_repository():
    return MockInventoryRepository()


@pytest.fixture
def sync_repository():
    return MockInventorySyncRepository()


@pytest.fixture
def inventory_service(inventory_repository, sync_repository):
    return InventoryService(inventory_repository, sync_repository)


@pytest.fixture
def validation_service(inventory_repository):
    return InventoryValidationService(inventory_repository)


class TestInventoryService:
    """Test cases for InventoryService."""
    
    def test_discover_item(self, inventory_service):
        """Test discovering a new inventory item."""
        item = inventory_service.discover_item(
            asset_type='hardware',
            marque='Dell',
            modele='Latitude 7420',
            numero_serie='SN123456',
            specifications={'cpu': 'Intel i7', 'ram': '16GB'}
        )
        
        assert item is not None
        assert item.status == InventoryStatus.DISCOVERED.value
        assert item.marque == 'Dell'
        assert item.modele == 'Latitude 7420'
        assert item.numero_serie == 'SN123456'
    
    def test_validate_item(self, validation_service):
        """Test validating an inventory item."""
        item = InventoryItem(
            asset_type='hardware',
            marque='Dell',
            modele='Latitude 7420',
            numero_serie='SN123456'
        )
        
        errors = validation_service.validate_item(item)
        assert len(errors) == 0
    
    def test_validate_item_missing_marque(self, validation_service):
        """Test validating an item with missing marque."""
        item = InventoryItem(
            asset_type='hardware',
            marque='',
            modele='Latitude 7420',
            numero_serie='SN123456'
        )
        
        errors = validation_service.validate_item(item)
        assert len(errors) > 0
        assert any('marque' in error.lower() for error in errors)
    
    def test_validate_duplicate_serial(self, inventory_repository, validation_service):
        """Test validating an item with duplicate serial number."""
        # Create first item
        item1 = InventoryItem(
            asset_type='hardware',
            marque='Dell',
            modele='Latitude 7420',
            numero_serie='SN123456'
        )
        inventory_repository.save(item1)
        
        # Try to validate duplicate
        item2 = InventoryItem(
            asset_type='hardware',
            marque='HP',
            modele='EliteBook',
            numero_serie='SN123456'
        )
        
        errors = validation_service.validate_item(item2)
        assert len(errors) > 0
        assert any('serial' in error.lower() or 'duplicate' in error.lower() for error in errors)


class TestInventoryItem:
    """Test cases for InventoryItem entity."""
    
    def test_inventory_item_creation(self):
        """Test creating an inventory item."""
        item = InventoryItem(
            asset_type='hardware',
            marque='Dell',
            modele='Latitude 7420',
            numero_serie='SN123456'
        )
        
        assert item.asset_type == 'hardware'
        assert item.marque == 'Dell'
        assert item.modele == 'Latitude 7420'
        assert item.numero_serie == 'SN123456'
    
    def test_inventory_item_validation(self):
        """Test inventory item validation."""
        item = InventoryItem(
            asset_type='hardware',
            marque='Dell',
            modele='Latitude 7420',
            numero_serie='SN123456'
        )
        
        # Should not raise exception
        item.validate()
    
    def test_inventory_item_validation_missing_serial(self):
        """Test validation with missing serial number."""
        item = InventoryItem(
            asset_type='hardware',
            marque='Dell',
            modele='Latitude 7420',
            numero_serie=''
        )
        
        with pytest.raises(ValidationException):
            item.validate()
    
    def test_status_transition_to_validated(self):
        """Test status transition to validated."""
        item = InventoryItem(
            asset_type='hardware',
            marque='Dell',
            modele='Latitude 7420',
            numero_serie='SN123456',
            status=InventoryStatus.DISCOVERED.value
        )
        
        item.mark_as_validated()
        assert item.status == InventoryStatus.VALIDATED.value
    
    def test_status_transition_to_synced(self):
        """Test status transition to synced."""
        item = InventoryItem(
            asset_type='hardware',
            marque='Dell',
            modele='Latitude 7420',
            numero_serie='SN123456',
            status=InventoryStatus.VALIDATED.value
        )
        
        item.mark_as_synced()
        assert item.status == InventoryStatus.SYNCED.value
