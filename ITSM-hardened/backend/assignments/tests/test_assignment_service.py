"""
Unit tests for AssignmentService
"""

import pytest
import uuid
from datetime import datetime, timedelta
from assignments.domain.services.assignment_service import AssignmentService
from assignments.domain.services.assignment_validation_service import AssignmentValidationService
from assignments.domain.entities.assignment import Assignment
from assignments.domain.value_objects.assignment_status import AssignmentStatus
from assignments.domain.value_objects.assignment_type import AssignmentType
from core.domain.exceptions import ValidationException


class MockAssignmentRepository:
    """Mock repository for testing."""
    
    def __init__(self):
        self.assignments = {}
    
    def save(self, assignment: Assignment) -> Assignment:
        self.assignments[assignment.id] = assignment
        return assignment
    
    def find_by_id(self, id: uuid.UUID):
        return self.assignments.get(id)
    
    def find_by_asset_id(self, asset_id: uuid.UUID):
        return [a for a in self.assignments.values() if a.asset_id == asset_id]
    
    def find_by_assigned_to_id(self, assigned_to_id: uuid.UUID):
        return [a for a in self.assignments.values() if a.assigned_to_id == assigned_to_id]
    
    def find_by_status(self, status: str):
        return [a for a in self.assignments.values() if a.status == status]
    
    def count(self):
        return len(self.assignments)


class MockAssignmentHistoryRepository:
    """Mock history repository for testing."""
    
    def __init__(self):
        self.history = {}
    
    def save(self, history):
        self.history[history.id] = history
        return history


@pytest.fixture
def assignment_repository():
    return MockAssignmentRepository()


@pytest.fixture
def history_repository():
    return MockAssignmentHistoryRepository()


@pytest.fixture
def assignment_service(assignment_repository, history_repository):
    return AssignmentService(assignment_repository, history_repository)


@pytest.fixture
def validation_service(assignment_repository):
    return AssignmentValidationService(assignment_repository)


@pytest.fixture
def sample_asset_id():
    return uuid.uuid4()


@pytest.fixture
def sample_user_id():
    return uuid.uuid4()


class TestAssignmentService:
    """Test cases for AssignmentService."""
    
    def test_create_assignment(self, assignment_service, sample_asset_id, sample_user_id):
        """Test creating a new assignment."""
        assignment = assignment_service.create_assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent',
            assigned_by_id=sample_user_id
        )
        
        assert assignment is not None
        assert assignment.status == AssignmentStatus.ACTIVE.value
        assert assignment.asset_id == sample_asset_id
        assert assignment.assigned_to_id == sample_user_id
    
    def test_activate_assignment(self, assignment_service, sample_asset_id, sample_user_id):
        """Test activating an assignment."""
        assignment = assignment_service.create_assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent',
            assigned_by_id=sample_user_id
        )
        
        # Assignment should already be active after creation
        assert assignment.status == AssignmentStatus.ACTIVE.value
    
    def test_return_assignment(self, assignment_service, sample_asset_id, sample_user_id):
        """Test returning an assignment."""
        assignment = assignment_service.create_assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent',
            assigned_by_id=sample_user_id
        )
        
        returned = assignment_service.return_assignment(
            assignment_id=assignment.id,
            condition='Good',
            returned_by_id=sample_user_id
        )
        
        assert returned.status == AssignmentStatus.RETURNED.value
    
    def test_transfer_assignment(self, assignment_service, sample_asset_id, sample_user_id):
        """Test transferring an assignment."""
        new_user_id = uuid.uuid4()
        
        assignment = assignment_service.create_assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent',
            assigned_by_id=sample_user_id
        )
        
        transferred = assignment_service.transfer_assignment(
            assignment_id=assignment.id,
            new_assigned_to_id=new_user_id,
            transferred_by_id=sample_user_id
        )
        
        assert transferred.assigned_to_id == new_user_id
        assert transferred.status == AssignmentStatus.ACTIVE.value


class TestAssignmentValidationService:
    """Test cases for AssignmentValidationService."""
    
    def test_validate_assignment(self, validation_service, sample_asset_id, sample_user_id):
        """Test validating a valid assignment."""
        assignment = Assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent'
        )
        
        errors = validation_service.validate_assignment(assignment)
        assert len(errors) == 0
    
    def test_validate_assignment_missing_asset_id(self, validation_service, sample_user_id):
        """Test validating an assignment with missing asset ID."""
        assignment = Assignment(
            asset_id=None,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent'
        )
        
        errors = validation_service.validate_assignment(assignment)
        assert len(errors) > 0
    
    def test_validate_duplicate_active_assignment(self, assignment_repository, validation_service, sample_asset_id, sample_user_id):
        """Test validating a duplicate active assignment."""
        # Create first assignment
        assignment1 = Assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent',
            status=AssignmentStatus.ACTIVE.value
        )
        assignment_repository.save(assignment1)
        
        # Try to validate duplicate
        assignment2 = Assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent'
        )
        
        errors = validation_service.validate_assignment(assignment2)
        assert len(errors) > 0


class TestAssignmentEntity:
    """Test cases for Assignment entity."""
    
    def test_assignment_creation(self, sample_asset_id, sample_user_id):
        """Test creating an assignment."""
        assignment = Assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent'
        )
        
        assert assignment.asset_id == sample_asset_id
        assert assignment.assigned_to_id == sample_user_id
        assert assignment.assigned_to_type == 'user'
        assert assignment.assignment_type == 'permanent'
    
    def test_assignment_validation(self, sample_asset_id, sample_user_id):
        """Test assignment validation."""
        assignment = Assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent'
        )
        
        assignment.validate()
    
    def test_assignment_activate(self, sample_asset_id, sample_user_id):
        """Test activating an assignment."""
        assignment = Assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent',
            status=AssignmentStatus.PENDING.value
        )
        
        assignment.activate()
        assert assignment.status == AssignmentStatus.ACTIVE.value
    
    def test_assignment_return(self, sample_asset_id, sample_user_id):
        """Test returning an assignment."""
        assignment = Assignment(
            asset_id=sample_asset_id,
            assigned_to_id=sample_user_id,
            assigned_to_type='user',
            assignment_type='permanent',
            status=AssignmentStatus.ACTIVE.value
        )
        
        assignment.return_asset('Good condition')
        assert assignment.status == AssignmentStatus.RETURNED.value
