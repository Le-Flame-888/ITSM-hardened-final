"""
Assignment Service
Domain service for asset assignment lifecycle management.
"""

from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from ..entities.assignment import Assignment
from ..entities.assignment_history import AssignmentHistory
from ..repositories.assignment_repository import AssignmentRepository
from ..repositories.assignment_history_repository import AssignmentHistoryRepository
from ..value_objects.assignment_status import AssignmentStatus
from ..value_objects.assignment_type import AssignmentType
from core.domain.exceptions import ValidationException


class AssignmentService:
    """
    Domain service for asset assignment lifecycle management.
    Handles business logic for creating, activating, suspending, returning,
    transferring, and cancelling asset assignments.
    """
    
    def __init__(
        self,
        assignment_repository: AssignmentRepository,
        history_repository: AssignmentHistoryRepository
    ):
        self.assignment_repository = assignment_repository
        self.history_repository = history_repository
    
    def create_assignment(
        self,
        asset_id: uuid.UUID,
        assigned_to_id: uuid.UUID,
        assigned_to_type: str = 'user',
        assignment_type: str = AssignmentType.PERMANENT.value,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        location_id: Optional[uuid.UUID] = None,
        purpose: Optional[str] = None,
        notes: Optional[str] = None,
        assigned_by_id: Optional[uuid.UUID] = None
    ) -> Assignment:
        """
        Create a new asset assignment.
        """
        # Check if asset already has an active assignment
        existing_active = self.assignment_repository.find_active_by_asset_id(asset_id)
        if existing_active:
            raise ValidationException(
                f"Asset already has an active assignment: {existing_active.id}"
            )
        
        assignment = Assignment(
            asset_id=asset_id,
            assigned_to_id=assigned_to_id,
            assigned_to_type=assigned_to_type,
            assignment_type=assignment_type,
            status=AssignmentStatus.PENDING.value,
            start_date=start_date,
            end_date=end_date,
            location_id=location_id,
            purpose=purpose,
            notes=notes,
            assigned_by_id=assigned_by_id
        )
        assignment.validate()
        
        saved_assignment = self.assignment_repository.save(assignment)
        
        # Record history
        self._record_history(
            assignment_id=saved_assignment.id,
            change_type=AssignmentHistory.ChangeType.CREATED,
            new_status=saved_assignment.status,
            changed_by_id=assigned_by_id
        )
        
        return saved_assignment
    
    def activate_assignment(
        self,
        assignment_id: uuid.UUID,
        activated_by_id: uuid.UUID
    ) -> Assignment:
        """
        Activate an assignment.
        """
        assignment = self.assignment_repository.find_by_id(assignment_id)
        if not assignment:
            raise ValidationException(f"Assignment not found: {assignment_id}")
        
        old_status = assignment.status
        assignment.activate()
        
        saved_assignment = self.assignment_repository.save(assignment)
        
        # Record history
        self._record_history(
            assignment_id=assignment_id,
            change_type=AssignmentHistory.ChangeType.ACTIVATED,
            old_status=old_status,
            new_status=assignment.status,
            changed_by_id=activated_by_id
        )
        
        return saved_assignment
    
    def suspend_assignment(
        self,
        assignment_id: uuid.UUID,
        reason: Optional[str] = None,
        suspended_by_id: Optional[uuid.UUID] = None
    ) -> Assignment:
        """
        Suspend an assignment.
        """
        assignment = self.assignment_repository.find_by_id(assignment_id)
        if not assignment:
            raise ValidationException(f"Assignment not found: {assignment_id}")
        
        old_status = assignment.status
        assignment.suspend(reason)
        
        saved_assignment = self.assignment_repository.save(assignment)
        
        # Record history
        self._record_history(
            assignment_id=assignment_id,
            change_type=AssignmentHistory.ChangeType.SUSPENDED,
            old_status=old_status,
            new_status=assignment.status,
            changed_by_id=suspended_by_id,
            change_reason=reason
        )
        
        return saved_assignment
    
    def resume_assignment(
        self,
        assignment_id: uuid.UUID,
        resumed_by_id: Optional[uuid.UUID] = None
    ) -> Assignment:
        """
        Resume a suspended assignment.
        """
        assignment = self.assignment_repository.find_by_id(assignment_id)
        if not assignment:
            raise ValidationException(f"Assignment not found: {assignment_id}")
        
        old_status = assignment.status
        assignment.resume()
        
        saved_assignment = self.assignment_repository.save(assignment)
        
        # Record history
        self._record_history(
            assignment_id=assignment_id,
            change_type=AssignmentHistory.ChangeType.RESUMED,
            old_status=old_status,
            new_status=assignment.status,
            changed_by_id=resumed_by_id
        )
        
        return saved_assignment
    
    def return_asset(
        self,
        assignment_id: uuid.UUID,
        condition: Optional[str] = None,
        returned_by_id: Optional[uuid.UUID] = None
    ) -> Assignment:
        """
        Return an asset from assignment.
        """
        assignment = self.assignment_repository.find_by_id(assignment_id)
        if not assignment:
            raise ValidationException(f"Assignment not found: {assignment_id}")
        
        old_status = assignment.status
        assignment.return_asset(condition)
        
        saved_assignment = self.assignment_repository.save(assignment)
        
        # Record history
        self._record_history(
            assignment_id=assignment_id,
            change_type=AssignmentHistory.ChangeType.RETURNED,
            old_status=old_status,
            new_status=assignment.status,
            changed_by_id=returned_by_id,
            change_reason=condition
        )
        
        return saved_assignment
    
    def transfer_assignment(
        self,
        assignment_id: uuid.UUID,
        new_assigned_to_id: uuid.UUID,
        reason: Optional[str] = None,
        transferred_by_id: Optional[uuid.UUID] = None
    ) -> Assignment:
        """
        Transfer an assignment to another user/organization.
        """
        assignment = self.assignment_repository.find_by_id(assignment_id)
        if not assignment:
            raise ValidationException(f"Assignment not found: {assignment_id}")
        
        old_assigned_to_id = assignment.assigned_to_id
        old_status = assignment.status
        assignment.transfer(new_assigned_to_id, reason)
        
        saved_assignment = self.assignment_repository.save(assignment)
        
        # Record history
        self._record_history(
            assignment_id=assignment_id,
            change_type=AssignmentHistory.ChangeType.TRANSFERRED,
            old_status=old_status,
            new_status=assignment.status,
            old_assigned_to_id=old_assigned_to_id,
            new_assigned_to_id=new_assigned_to_id,
            changed_by_id=transferred_by_id,
            change_reason=reason
        )
        
        return saved_assignment
    
    def cancel_assignment(
        self,
        assignment_id: uuid.UUID,
        reason: Optional[str] = None,
        cancelled_by_id: Optional[uuid.UUID] = None
    ) -> Assignment:
        """
        Cancel an assignment.
        """
        assignment = self.assignment_repository.find_by_id(assignment_id)
        if not assignment:
            raise ValidationException(f"Assignment not found: {assignment_id}")
        
        old_status = assignment.status
        assignment.cancel(reason)
        
        saved_assignment = self.assignment_repository.save(assignment)
        
        # Record history
        self._record_history(
            assignment_id=assignment_id,
            change_type=AssignmentHistory.ChangeType.CANCELLED,
            old_status=old_status,
            new_status=assignment.status,
            changed_by_id=cancelled_by_id,
            change_reason=reason
        )
        
        return saved_assignment
    
    def get_assignment_history(self, assignment_id: uuid.UUID) -> List[AssignmentHistory]:
        """
        Get the complete history of an assignment.
        """
        return self.history_repository.find_by_assignment_id_ordered(assignment_id)
    
    def get_user_assignments(self, user_id: uuid.UUID) -> List[Assignment]:
        """
        Get all assignments for a user.
        """
        return self.assignment_repository.find_by_assigned_to_id(user_id)
    
    def get_user_active_assignments(self, user_id: uuid.UUID) -> List[Assignment]:
        """
        Get all active assignments for a user.
        """
        return self.assignment_repository.find_active_by_assigned_to_id(user_id)
    
    def get_asset_assignments(self, asset_id: uuid.UUID) -> List[Assignment]:
        """
        Get all assignments for an asset.
        """
        return self.assignment_repository.find_by_asset_id(asset_id)
    
    def get_expired_assignments(self) -> List[Assignment]:
        """
        Get all expired assignments.
        """
        return self.assignment_repository.find_expired_assignments()
    
    def get_assignment_statistics(self) -> Dict[str, Any]:
        """
        Get assignment statistics.
        """
        total = self.assignment_repository.count()
        pending = self.assignment_repository.count_by_status(AssignmentStatus.PENDING.value)
        active = self.assignment_repository.count_by_status(AssignmentStatus.ACTIVE.value)
        suspended = self.assignment_repository.count_by_status(AssignmentStatus.SUSPENDED.value)
        returned = self.assignment_repository.count_by_status(AssignmentStatus.RETURNED.value)
        transferred = self.assignment_repository.count_by_status(AssignmentStatus.TRANSFERRED.value)
        cancelled = self.assignment_repository.count_by_status(AssignmentStatus.CANCELLED.value)
        expired = len(self.get_expired_assignments())
        
        return {
            'total': total,
            'pending': pending,
            'active': active,
            'suspended': suspended,
            'returned': returned,
            'transferred': transferred,
            'cancelled': cancelled,
            'expired': expired,
            'completion_rate': ((returned + cancelled) / total * 100) if total > 0 else 0
        }
    
    def _record_history(
        self,
        assignment_id: uuid.UUID,
        change_type: str,
        old_status: Optional[str] = None,
        new_status: Optional[str] = None,
        old_assigned_to_id: Optional[uuid.UUID] = None,
        new_assigned_to_id: Optional[uuid.UUID] = None,
        changed_by_id: Optional[uuid.UUID] = None,
        change_reason: Optional[str] = None
    ) -> AssignmentHistory:
        """Record an assignment history entry."""
        history = AssignmentHistory(
            assignment_id=assignment_id,
            change_type=change_type,
            old_status=old_status,
            new_status=new_status,
            old_assigned_to_id=old_assigned_to_id,
            new_assigned_to_id=new_assigned_to_id,
            changed_by_id=changed_by_id,
            change_reason=change_reason
        )
        history.validate()
        return self.history_repository.save(history)
