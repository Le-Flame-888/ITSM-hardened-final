"""
Asset Command Handler
Handler for asset commands following CQRS pattern.
"""

from typing import Dict, Any
import uuid
from core.application.commands.base_command import CommandHandler, BaseCommand
from core.domain.exceptions import ValidationException
from assets.application.commands.create_asset_command import CreateAssetCommand
from assets.application.commands.update_asset_command import UpdateAssetCommand
from assets.application.commands.assign_asset_command import AssignAssetCommand
from assets.application.commands.transfer_asset_command import TransferAssetCommand
from assets.application.commands.return_asset_command import ReturnAssetCommand
from assets.application.commands.retire_asset_command import RetireAssetCommand
from assets.domain.entities.hardware_asset import HardwareAsset
from assets.domain.repositories.asset_repository import AssetRepository
from assignments.domain.entities.assignment import Assignment
from assignments.domain.repositories.assignment_repository import AssignmentRepository
from events.domain.services.event_service import EventService
from events.domain.value_objects.event_type import EventType


class AssetCommandHandler(CommandHandler[Dict[str, Any]]):
    """
    Handler for asset commands.
    Executes commands and returns results.
    """
    
    def __init__(
        self,
        asset_repository: AssetRepository,
        assignment_repository: AssignmentRepository,
        event_service: EventService
    ):
        self.asset_repository = asset_repository
        self.assignment_repository = assignment_repository
        self.event_service = event_service
    
    def handle(self, command: BaseCommand) -> Dict[str, Any]:
        """Handle the command and return a result."""
        if isinstance(command, CreateAssetCommand):
            return self._handle_create_asset(command)
        elif isinstance(command, UpdateAssetCommand):
            return self._handle_update_asset(command)
        elif isinstance(command, AssignAssetCommand):
            return self._handle_assign_asset(command)
        elif isinstance(command, TransferAssetCommand):
            return self._handle_transfer_asset(command)
        elif isinstance(command, ReturnAssetCommand):
            return self._handle_return_asset(command)
        elif isinstance(command, RetireAssetCommand):
            return self._handle_retire_asset(command)
        else:
            raise ValidationException(f"Unknown command type: {type(command)}")
    
    def can_handle(self, command: BaseCommand) -> bool:
        """Check if this handler can handle the given command."""
        return isinstance(command, (
            CreateAssetCommand,
            UpdateAssetCommand,
            AssignAssetCommand,
            TransferAssetCommand,
            ReturnAssetCommand,
            RetireAssetCommand
        ))
    
    def _handle_create_asset(self, command: CreateAssetCommand) -> Dict[str, Any]:
        """Handle create asset command."""
        command.validate()
        
        asset = HardwareAsset(
            asset_tag=command.asset_tag,
            designation=command.designation,
            hardware_type=command.hardware_type or HardwareAsset.HardwareType.PC,
            marque=command.marque,
            modele=command.modele,
            numero_serie=command.numero_serie,
            category_id=command.category_id,
            date_achat=command.date_achat,
            fin_garantie=command.fin_garantie,
            specifications=command.specifications,
            fournisseur_id=command.fournisseur_id,
            marche_bc=command.marche_bc,
            ministry_id=command.ministry_id,
            direction_id=command.direction_id,
            service_id=command.service_id,
            office_id=command.office_id,
            location_id=command.location_id,
            created_by_id=command.created_by_id
        )
        asset.validate()
        
        saved_asset = self.asset_repository.save(asset)
        
        # Create event
        self.event_service.create_lifecycle_event(
            asset_id=saved_asset.id,
            event_type=EventType.CREATED.value,
            title=f"Asset created: {saved_asset.marque} {saved_asset.modele}",
            user_id=command.created_by_id,
            event_data={'asset_type': saved_asset.asset_type}
        )
        
        return {'asset_id': str(saved_asset.id), 'status': 'created'}
    
    def _handle_update_asset(self, command: UpdateAssetCommand) -> Dict[str, Any]:
        """Handle update asset command."""
        command.validate()
        
        asset = self.asset_repository.find_by_id(command.asset_id)
        if not asset:
            raise ValidationException(f"Asset not found: {command.asset_id}")
        
        # Update fields
        if command.asset_tag is not None:
            asset.asset_tag = command.asset_tag
        if command.designation is not None:
            asset.designation = command.designation
        if command.marque is not None:
            asset.marque = command.marque
        if command.modele is not None:
            asset.modele = command.modele
        if command.category_id is not None:
            asset.category_id = command.category_id
        if command.date_achat is not None:
            asset.date_achat = command.date_achat
        if command.fin_garantie is not None:
            asset.fin_garantie = command.fin_garantie
        if command.specifications is not None:
            asset.specifications = command.specifications
        if command.fournisseur_id is not None:
            asset.fournisseur_id = command.fournisseur_id
        if command.marche_bc is not None:
            asset.marche_bc = command.marche_bc
        if command.ministry_id is not None:
            asset.ministry_id = command.ministry_id
        if command.direction_id is not None:
            asset.direction_id = command.direction_id
        if command.service_id is not None:
            asset.service_id = command.service_id
        if command.office_id is not None:
            asset.office_id = command.office_id
        if command.location_id is not None:
            asset.location_id = command.location_id
        
        asset.validate()
        saved_asset = self.asset_repository.save(asset)
        
        # Create event
        self.event_service.create_event(
            asset_id=saved_asset.id,
            event_type=EventType.UPDATED.value,
            title=f"Asset updated: {saved_asset.marque} {saved_asset.modele}",
            user_id=command.updated_by_id
        )
        
        return {'asset_id': str(saved_asset.id), 'status': 'updated'}
    
    def _handle_assign_asset(self, command: AssignAssetCommand) -> Dict[str, Any]:
        """Handle assign asset command."""
        command.validate()
        
        asset = self.asset_repository.find_by_id(command.asset_id)
        if not asset:
            raise ValidationException(f"Asset not found: {command.asset_id}")
        
        if not asset.can_be_assigned():
            raise ValidationException(f"Asset cannot be assigned. Current status: {asset.status}")
        
        assignment = Assignment(
            asset_id=command.asset_id,
            assigned_to_id=command.assigned_to_id,
            assigned_to_type=command.assigned_to_type,
            assignment_type=command.assignment_type,
            start_date=command.start_date,
            end_date=command.end_date,
            location_id=command.location_id,
            purpose=command.purpose,
            notes=command.notes,
            assigned_by_id=command.assigned_by_id
        )
        assignment.validate()
        assignment.activate()
        
        saved_assignment = self.assignment_repository.save(assignment)
        
        # Create event
        self.event_service.create_lifecycle_event(
            asset_id=command.asset_id,
            event_type=EventType.ASSIGNED.value,
            title=f"Asset assigned to {command.assigned_to_id}",
            user_id=command.assigned_by_id,
            event_data={'assignment_id': str(saved_assignment.id)}
        )
        
        return {'assignment_id': str(saved_assignment.id), 'status': 'assigned'}
    
    def _handle_transfer_asset(self, command: TransferAssetCommand) -> Dict[str, Any]:
        """Handle transfer asset command."""
        command.validate()
        
        assignment = self.assignment_repository.find_by_id(command.assignment_id)
        if not assignment:
            raise ValidationException(f"Assignment not found: {command.assignment_id}")
        
        old_assigned_to_id = assignment.assigned_to_id
        assignment.transfer(command.new_assigned_to_id, command.reason)
        
        saved_assignment = self.assignment_repository.save(assignment)
        
        # Create event
        self.event_service.create_lifecycle_event(
            asset_id=assignment.asset_id,
            event_type=EventType.TRANSFERRED.value,
            title=f"Asset transferred from {old_assigned_to_id} to {command.new_assigned_to_id}",
            user_id=command.transferred_by_id,
            event_data={
                'assignment_id': str(saved_assignment.id),
                'from': str(old_assigned_to_id),
                'to': str(command.new_assigned_to_id)
            }
        )
        
        return {'assignment_id': str(saved_assignment.id), 'status': 'transferred'}
    
    def _handle_return_asset(self, command: ReturnAssetCommand) -> Dict[str, Any]:
        """Handle return asset command."""
        command.validate()
        
        assignment = self.assignment_repository.find_by_id(command.assignment_id)
        if not assignment:
            raise ValidationException(f"Assignment not found: {command.assignment_id}")
        
        assignment.return_asset(command.condition)
        
        saved_assignment = self.assignment_repository.save(assignment)
        
        # Create event
        self.event_service.create_lifecycle_event(
            asset_id=assignment.asset_id,
            event_type=EventType.RETURNED.value,
            title=f"Asset returned from {assignment.assigned_to_id}",
            user_id=command.returned_by_id,
            event_data={'assignment_id': str(saved_assignment.id)}
        )
        
        return {'assignment_id': str(saved_assignment.id), 'status': 'returned'}
    
    def _handle_retire_asset(self, command: RetireAssetCommand) -> Dict[str, Any]:
        """Handle retire asset command."""
        command.validate()
        
        asset = self.asset_repository.find_by_id(command.asset_id)
        if not asset:
            raise ValidationException(f"Asset not found: {command.asset_id}")
        
        if not asset.can_be_retired():
            raise ValidationException(f"Asset cannot be retired. Current status: {asset.status}")
        
        asset.retire()
        saved_asset = self.asset_repository.save(asset)
        
        # Create event
        self.event_service.create_lifecycle_event(
            asset_id=command.asset_id,
            event_type=EventType.RETIRED.value,
            title=f"Asset retired: {asset.marque} {asset.modele}",
            user_id=command.retired_by_id,
            event_data={'reason': command.reason}
        )
        
        return {'asset_id': str(saved_asset.id), 'status': 'retired'}
