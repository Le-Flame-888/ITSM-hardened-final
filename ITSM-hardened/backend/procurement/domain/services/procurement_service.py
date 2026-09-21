"""
Procurement Service
Domain service for procurement management.
"""

from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from ..entities.supplier import Supplier
from ..entities.contract import Contract
from ..entities.purchase_order import PurchaseOrder
from ..entities.warranty import Warranty
from ..repositories.supplier_repository import SupplierRepository
from ..repositories.contract_repository import ContractRepository
from ..repositories.purchase_order_repository import PurchaseOrderRepository
from ..repositories.warranty_repository import WarrantyRepository
from ..value_objects.contract_status import ContractStatus
from ..value_objects.po_status import POStatus
from core.domain.exceptions import ValidationException


class ProcurementService:
    """
    Domain service for procurement management.
    Handles business logic for suppliers, contracts, purchase orders, and warranties.
    """
    
    def __init__(
        self,
        supplier_repository: SupplierRepository,
        contract_repository: ContractRepository,
        po_repository: PurchaseOrderRepository,
        warranty_repository: WarrantyRepository
    ):
        self.supplier_repository = supplier_repository
        self.contract_repository = contract_repository
        self.po_repository = po_repository
        self.warranty_repository = warranty_repository
    
    # Supplier methods
    def create_supplier(
        self,
        name: str,
        supplier_type: str = Supplier.SupplierType.MIXED,
        contact_person: Optional[str] = None,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        address: Optional[str] = None,
        city: Optional[str] = None,
        country: str = 'Morocco',
        tax_id: Optional[str] = None,
        notes: Optional[str] = None,
        created_by_id: Optional[uuid.UUID] = None
    ) -> Supplier:
        """Create a new supplier."""
        supplier = Supplier(
            name=name,
            supplier_type=supplier_type,
            contact_person=contact_person,
            email=email,
            phone=phone,
            address=address,
            city=city,
            country=country,
            tax_id=tax_id,
            notes=notes,
            created_by_id=created_by_id
        )
        supplier.validate()
        return self.supplier_repository.save(supplier)
    
    def update_supplier_rating(self, supplier_id: uuid.UUID, rating: float) -> Supplier:
        """Update supplier rating."""
        supplier = self.supplier_repository.find_by_id(supplier_id)
        if not supplier:
            raise ValidationException(f"Supplier not found: {supplier_id}")
        
        supplier.update_rating(rating)
        return self.supplier_repository.save(supplier)
    
    # Contract methods
    def create_contract(
        self,
        supplier_id: uuid.UUID,
        contract_type: str = Contract.ContractType.PURCHASE,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        value: Optional[float] = None,
        currency: str = 'MAD',
        description: Optional[str] = None,
        terms_and_conditions: Optional[str] = None,
        renewal_option: bool = False,
        auto_renew: bool = False,
        notice_period_days: int = 30,
        notes: Optional[str] = None,
        created_by_id: Optional[uuid.UUID] = None
    ) -> Contract:
        """Create a new contract."""
        contract = Contract(
            supplier_id=supplier_id,
            contract_type=contract_type,
            status=ContractStatus.DRAFT.value,
            start_date=start_date,
            end_date=end_date,
            value=value,
            currency=currency,
            description=description,
            terms_and_conditions=terms_and_conditions,
            renewal_option=renewal_option,
            auto_renew=auto_renew,
            notice_period_days=notice_period_days,
            notes=notes,
            created_by_id=created_by_id
        )
        contract.validate()
        return self.contract_repository.save(contract)
    
    def approve_contract(self, contract_id: uuid.UUID, approved_by_id: uuid.UUID) -> Contract:
        """Approve a contract."""
        contract = self.contract_repository.find_by_id(contract_id)
        if not contract:
            raise ValidationException(f"Contract not found: {contract_id}")
        
        contract.approve(approved_by_id)
        return self.contract_repository.save(contract)
    
    def renew_contract(self, contract_id: uuid.UUID, new_end_date: datetime) -> Contract:
        """Renew a contract."""
        contract = self.contract_repository.find_by_id(contract_id)
        if not contract:
            raise ValidationException(f"Contract not found: {contract_id}")
        
        contract.renew(new_end_date)
        return self.contract_repository.save(contract)
    
    # Purchase Order methods
    def create_purchase_order(
        self,
        supplier_id: uuid.UUID,
        items: List[Dict[str, Any]],
        total_amount: float,
        currency: str = 'MAD',
        contract_id: Optional[uuid.UUID] = None,
        expected_delivery_date: Optional[datetime] = None,
        billing_address: Optional[str] = None,
        shipping_address: Optional[str] = None,
        payment_terms: Optional[str] = None,
        notes: Optional[str] = None,
        requested_by_id: Optional[uuid.UUID] = None
    ) -> PurchaseOrder:
        """Create a new purchase order."""
        po = PurchaseOrder(
            supplier_id=supplier_id,
            contract_id=contract_id,
            status=POStatus.DRAFT.value,
            total_amount=total_amount,
            currency=currency,
            items=items,
            expected_delivery_date=expected_delivery_date,
            billing_address=billing_address,
            shipping_address=shipping_address,
            payment_terms=payment_terms,
            notes=notes,
            requested_by_id=requested_by_id
        )
        po.validate()
        return self.po_repository.save(po)
    
    def submit_purchase_order(self, po_id: uuid.UUID) -> PurchaseOrder:
        """Submit a purchase order for approval."""
        po = self.po_repository.find_by_id(po_id)
        if not po:
            raise ValidationException(f"Purchase order not found: {po_id}")
        
        po.submit()
        return self.po_repository.save(po)
    
    def approve_purchase_order(self, po_id: uuid.UUID, approved_by_id: uuid.UUID) -> PurchaseOrder:
        """Approve a purchase order."""
        po = self.po_repository.find_by_id(po_id)
        if not po:
            raise ValidationException(f"Purchase order not found: {po_id}")
        
        po.approve(approved_by_id)
        return self.po_repository.save(po)
    
    def place_order(self, po_id: uuid.UUID) -> PurchaseOrder:
        """Place order with supplier."""
        po = self.po_repository.find_by_id(po_id)
        if not po:
            raise ValidationException(f"Purchase order not found: {po_id}")
        
        po.place_order()
        return self.po_repository.save(po)
    
    def mark_po_received(self, po_id: uuid.UUID) -> PurchaseOrder:
        """Mark purchase order as received."""
        po = self.po_repository.find_by_id(po_id)
        if not po:
            raise ValidationException(f"Purchase order not found: {po_id}")
        
        po.mark_received()
        return self.po_repository.save(po)
    
    # Warranty methods
    def create_warranty(
        self,
        asset_id: uuid.UUID,
        warranty_type: str = Warranty.WarrantyType.STANDARD,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        provider: Optional[str] = None,
        contract_number: Optional[str] = None,
        coverage_details: Optional[str] = None,
        terms: Optional[str] = None,
        deductible: Optional[float] = None,
        currency: str = 'MAD',
        notes: Optional[str] = None,
        created_by_id: Optional[uuid.UUID] = None
    ) -> Warranty:
        """Create a new warranty."""
        warranty = Warranty(
            asset_id=asset_id,
            warranty_type=warranty_type,
            status=Warranty.WarrantyStatus.ACTIVE.value,
            start_date=start_date,
            end_date=end_date,
            provider=provider,
            contract_number=contract_number,
            coverage_details=coverage_details,
            terms=terms,
            deductible=deductible,
            currency=currency,
            notes=notes,
            created_by_id=created_by_id
        )
        warranty.validate()
        return self.warranty_repository.save(warranty)
    
    def submit_warranty_claim(self, warranty_id: uuid.UUID) -> Warranty:
        """Submit a warranty claim."""
        warranty = self.warranty_repository.find_by_id(warranty_id)
        if not warranty:
            raise ValidationException(f"Warranty not found: {warranty_id}")
        
        warranty.submit_claim()
        return self.warranty_repository.save(warranty)
    
    def approve_warranty_claim(self, warranty_id: uuid.UUID) -> Warranty:
        """Approve a warranty claim."""
        warranty = self.warranty_repository.find_by_id(warranty_id)
        if not warranty:
            raise ValidationException(f"Warranty not found: {warranty_id}")
        
        warranty.approve_claim()
        return self.warranty_repository.save(warranty)
    
    # Statistics and queries
    def get_procurement_statistics(self) -> Dict[str, Any]:
        """Get procurement statistics."""
        total_suppliers = self.supplier_repository.count()
        active_suppliers = len(self.supplier_repository.find_active())
        preferred_suppliers = len(self.supplier_repository.find_preferred())
        
        total_contracts = self.contract_repository.count()
        active_contracts = self.contract_repository.count_by_status(ContractStatus.ACTIVE.value)
        expiring_contracts = len(self.contract_repository.find_expiring_soon(30))
        
        total_pos = self.po_repository.count()
        pending_pos = self.po_repository.count_by_status(POStatus.SUBMITTED.value)
        approved_pos = self.po_repository.count_by_status(POStatus.APPROVED.value)
        received_pos = self.po_repository.count_by_status(POStatus.RECEIVED.value)
        overdue_pos = len(self.po_repository.find_overdue())
        
        total_warranties = self.warranty_repository.count()
        active_warranties = self.warranty_repository.count_by_status(Warranty.WarrantyStatus.ACTIVE.value)
        expiring_warranties = len(self.warranty_repository.find_expiring_soon(30))
        
        return {
            'suppliers': {
                'total': total_suppliers,
                'active': active_suppliers,
                'preferred': preferred_suppliers,
            },
            'contracts': {
                'total': total_contracts,
                'active': active_contracts,
                'expiring_soon': expiring_contracts,
            },
            'purchase_orders': {
                'total': total_pos,
                'pending': pending_pos,
                'approved': approved_pos,
                'received': received_pos,
                'overdue': overdue_pos,
            },
            'warranties': {
                'total': total_warranties,
                'active': active_warranties,
                'expiring_soon': expiring_warranties,
            }
        }
