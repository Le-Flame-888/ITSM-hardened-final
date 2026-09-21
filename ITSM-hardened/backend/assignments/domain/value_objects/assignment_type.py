"""
Assignment Type Value Object
Represents the type of asset assignment.
"""

from enum import Enum


class AssignmentType(Enum):
    """Assignment type enumeration."""
    PERMANENT = 'permanent'
    TEMPORARY = 'temporary'
    LOAN = 'loan'
    PROJECT = 'project'
    MAINTENANCE = 'maintenance'
    
    CHOICES = [
        (PERMANENT, 'Permanent'),
        (TEMPORARY, 'Temporary'),
        (LOAN, 'Loan'),
        (PROJECT, 'Project'),
        (MAINTENANCE, 'Maintenance'),
    ]
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: str) -> 'AssignmentType':
        """Create AssignmentType from string."""
        for assignment_type in cls:
            if assignment_type.value == value:
                return assignment_type
        raise ValueError(f"Invalid assignment type: {value}")
    
    def requires_end_date(self) -> bool:
        """Check if assignment type requires an end date."""
        return self in [self.TEMPORARY, self.LOAN, self.PROJECT]
