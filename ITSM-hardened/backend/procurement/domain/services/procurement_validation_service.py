"""
Procurement Validation Service
Domain service for validating procurement data and business rules.
"""

from typing import List, Optional
import uuid
from datetime import datetime
from ..entities.supplier import Supplier
from ..entities.contract import Contract
from ..entities.purchase_order import PurchaseOrder
from ..entities.warranty import Warranty
from ..repositories.supplier_repository import SupplierRepository
from ..repositories.contract_repository import ContractRepository
from ..repositories.purchase_order_repository import PurchaseOrderRepository
from core.domain.exceptions import ValidationException


class ProcurementValidationService:
    """
    Domain service for validating procurement data and business rules.
    Ensures procurement entities comply with organizational policies and constraints.
    """
    
    def __init__(
        self,
        supplier_repository: SupplierRepository,
        contract_repository: ContractRepository,
        po_repository: PurchaseOrderRepository
    ):
        self.supplier_repository = supplier_repository
        self.contract_repository = contract_repository
        self.po_repository = po_repository
    
    def validate_supplier(self, supplier: Supplier) -> List[str]:
        """Validate a supplier and return list of errors."""
        errors = []
        
        try:
            supplier.validate()
        except ValidationException as e:
            errors.append(str(e))
        
        # Check for duplicate supplier names
        existing = self.supplier_repository.find_by_name(supplier.name)
        for s in existing:
            if s.id != supplier.id:
                errors.append(f"Supplier with name '{supplier.name}' already exists")
        
        return errors
    
    def validate_contract(self, contract: Contract) -> List[str]:
        """Validate a contract and return list of errors."""
        errors = []
        
        try:
            contract.validate()
        except ValidationException as e:
            errors.append(str(e))
        
        # Check if supplier exists
        supplier = self.supplier_repository.find_by_id(contract.supplier_id)
        if not supplier:
            errors.append("Supplier not found")
        
        # Check contract duration
        if contract.start_date and contract.end_date:
            duration_days = (contract.end_date - contract.start_date).days
            if duration_days > 3650:  # More than 10 years
                errors.append("Contract duration exceeds maximum allowed (10 years)")
            if duration_days < 1:
                errors.append("Contract duration must be at least 1 day")
        
        # Check value constraints
        if contract.value and contract.value > 10000000:
            errors.append("Contract value exceeds maximum allowed (10,000,000)")
        
        return errors
    
    def validate_purchase_order(self, po: PurchaseOrder) -> List[str]:
        """Validate a purchase order and return list of errors."""
        errors = []
        
        try:
            po.validate()
        except ValidationException as e:
            errors.append(str(e))
        
        # Check if supplier exists
        supplier = self.supplier_repository.find_by_id(po.supplier_id)
        if not supplier:
            errors.append("Supplier not found")
        
        # Check if contract exists (if specified)
        if po.contract_id:
            contract = self.contract_repository.find_by_id(po.contract_id)
            if not contract:
                errors.append("Contract not found")
            elif contract.supplier_id != po.supplier_id:
                errors.append("Contract does not belong to the specified supplier")
        
        # Check if supplier is active
        if supplier and not supplier.is_active:
            errors.append("Supplier is not active")
        
        # Check total amount constraints
        if po.total_amount and po.total_amount > 1000000:
            errors.append("Purchase order total exceeds maximum allowed (1,000,000)")
        
        return errors
    
    def validate_warranty(self, warranty: Warranty) -> List[str]:
        """Validate a warranty and return list of errors."""
        errors = []
        
        try:
            warranty.validate()
        except ValidationException as e:
            errors.append(str(e))
        
        # Check warranty duration
        if warranty.start_date and warranty.end_date:
            duration_days = (warranty.end_date - warranty.start_date).days
            if duration_days > 3650:  # More than 10 years
                errors.append("Warranty duration exceeds maximum allowed (10 years)")
        
        # Check deductible constraints
        if warranty.deductible and warranty.deductible > 100000:
            errors.append("Deductible exceeds maximum allowed (100,000)")
        
        return errors
    
    def validate_contract_renewal(
        self,
        contract: Contract,
        new_end_date: datetime
    ) -> List[str]:
        """Validate if a contract can be renewed."""
        errors = []
        
        if not contract.renewal_option:
            errors.append("Contract does not have renewal option")
        
        if new_end_date <= datetime.utcnow():
            errors.append("New end date must be in the future")
        
        if contract.end_date:
            duration_days = (new_end_date - datetime.utcnow()).days
            if duration_days > 3650:
                errors.append("Renewal period exceeds maximum allowed (10 years)")
        
        return errors
