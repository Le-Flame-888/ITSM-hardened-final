"""
Assignment Validation Service
Domain service for validating assignment data and business rules.
"""

from typing import List, Optional
import uuid
from datetime import datetime
from ..entities.assignment import Assignment
from ..repositories.assignment_repository import AssignmentRepository
from ..value_objects.assignment_status import AssignmentStatus
from ..value_objects.assignment_type import AssignmentType
from core.domain.exceptions import ValidationException


class AssignmentValidationService:
    """
    Domain service for validating assignment data and business rules.
    Ensures assignments comply with organizational policies and constraints.
    """
    
    def __init__(self, assignment_repository: AssignmentRepository):
        self.assignment_repository = assignment_repository
    
    def validate_assignment(self, assignment: Assignment) -> List[str]:
        """
        Validate an assignment and return list of errors.
        """
        errors = []
        
        # Basic validation
        try:
            assignment.validate()
        except ValidationException as e:
            errors.append(str(e))
        
        # Business rule validation
        business_errors = self._validate_business_rules(assignment)
        errors.extend(business_errors)
        
        return errors
    
    def _validate_business_rules(self, assignment: Assignment) -> List[str]:
        """Validate business rules for assignments."""
        errors = []
        
        # Check for active assignment on asset
        existing_active = self.assignment_repository.find_active_by_asset_id(
            assignment.asset_id
        )
        if existing_active and existing_active.id != assignment.id:
            errors.append(
                f"Asset already has an active assignment: {existing_active.id}"
            )
        
        # Check assignment type constraints
        assignment_type = AssignmentType.from_string(assignment.assignment_type)
        if assignment_type.requires_end_date() and not assignment.end_date:
            errors.append(
                f"Assignment type {assignment_type.value} requires an end date"
            )
        
        # Check date constraints
        if assignment.start_date and assignment.end_date:
            if assignment.start_date > assignment.end_date:
                errors.append("Start date must be before end date")
            
            # Check if assignment duration is reasonable
            duration_days = (assignment.end_date - assignment.start_date).days
            if duration_days > 3650:  # More than 10 years
                errors.append("Assignment duration exceeds maximum allowed (10 years)")
            
            if duration_days < 1:
                errors.append("Assignment duration must be at least 1 day")
        
        # Check if user has too many active assignments
        if assignment.assigned_to_type == 'user':
            user_assignments = self.assignment_repository.find_active_by_assigned_to_id(
                assignment.assigned_to_id
            )
            if len(user_assignments) >= 10:  # Configurable limit
                errors.append(
                    f"User already has {len(user_assignments)} active assignments "
                    "(maximum 10)"
                )
        
        return errors
    
    def validate_assignment_transition(
        self,
        assignment: Assignment,
        new_status: str
    ) -> List[str]:
        """
        Validate if an assignment can transition to a new status.
        """
        errors = []
        
        current_status = AssignmentStatus.from_string(assignment.status)
        target_status = AssignmentStatus.from_string(new_status)
        
        # Define valid transitions
        valid_transitions = {
            AssignmentStatus.PENDING: [
                AssignmentStatus.ACTIVE,
                AssignmentStatus.CANCELLED
            ],
            AssignmentStatus.ACTIVE: [
                AssignmentStatus.SUSPENDED,
                AssignmentStatus.RETURNED,
                AssignmentStatus.TRANSFERRED,
                AssignmentStatus.CANCELLED
            ],
            AssignmentStatus.SUSPENDED: [
                AssignmentStatus.ACTIVE,
                AssignmentStatus.CANCELLED
            ],
            AssignmentStatus.RETURNED: [],  # Terminal state
            AssignmentStatus.TRANSFERRED: [],  # Terminal state
            AssignmentStatus.CANCELLED: [],  # Terminal state
        }
        
        if target_status not in valid_transitions.get(current_status, []):
            errors.append(
                f"Cannot transition from {current_status.value} to {target_status.value}"
            )
        
        # Additional validation for specific transitions
        if target_status == AssignmentStatus.RETURNED:
            if assignment.is_expired():
                errors.append("Assignment is expired - should be marked as expired, not returned")
        
        return errors
    
    def validate_transfer(
        self,
        assignment: Assignment,
        new_assigned_to_id: uuid.UUID
    ) -> List[str]:
        """
        Validate if an assignment can be transferred.
        """
        errors = []
        
        # Check if assignment is active
        if assignment.status != AssignmentStatus.ACTIVE.value:
            errors.append(
                f"Cannot transfer assignment with status: {assignment.status}"
            )
        
        # Check if new assignee already has too many active assignments
        if assignment.assigned_to_type == 'user':
            new_assignee_assignments = self.assignment_repository.find_active_by_assigned_to_id(
                new_assigned_to_id
            )
            if len(new_assignee_assignments) >= 10:
                errors.append(
                    f"New assignee already has {len(new_assignee_assignments)} "
                    "active assignments (maximum 10)"
                )
        
        return errors
