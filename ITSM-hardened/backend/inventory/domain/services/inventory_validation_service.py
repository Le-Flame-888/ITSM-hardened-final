"""
Inventory Validation Service
Domain service for validating inventory data.
"""

from typing import List, Dict, Any, Optional
import uuid
import re
from ..entities.inventory_item import InventoryItem
from ..repositories.inventory_repository import InventoryRepository
from core.domain.exceptions import ValidationException


class InventoryValidationService:
    """
    Domain service for validating inventory data.
    Ensures inventory items meet business rules before synchronization.
    """
    
    def __init__(self, inventory_repository: InventoryRepository):
        self.inventory_repository = inventory_repository
    
    def validate_inventory_item(self, item: InventoryItem) -> List[str]:
        """
        Validate an inventory item and return list of errors.
        """
        errors = []
        
        # Required fields
        if not item.serial_number and not item.mac_address:
            errors.append("At least one of serial_number or mac_address is required")
        
        # Serial number format validation
        if item.serial_number:
            serial_errors = self._validate_serial_number(item.serial_number)
            errors.extend(serial_errors)
        
        # MAC address format validation
        if item.mac_address:
            mac_errors = self._validate_mac_address(item.mac_address)
            errors.extend(mac_errors)
        
        # IP address format validation
        if item.ip_address:
            ip_errors = self._validate_ip_address(item.ip_address)
            errors.extend(ip_errors)
        
        # Hostname validation
        if item.hostname:
            hostname_errors = self._validate_hostname(item.hostname)
            errors.extend(hostname_errors)
        
        # Check for duplicates
        duplicate_errors = self._check_for_duplicates(item)
        errors.extend(duplicate_errors)
        
        # Business rule validation
        business_errors = self._validate_business_rules(item)
        errors.extend(business_errors)
        
        return errors
    
    def _validate_serial_number(self, serial_number: str) -> List[str]:
        """Validate serial number format."""
        errors = []
        
        if len(serial_number) < 3:
            errors.append("Serial number must be at least 3 characters")
        
        if len(serial_number) > 150:
            errors.append("Serial number must not exceed 150 characters")
        
        # Check for common invalid characters
        if re.search(r'[<>"\'\\]', serial_number):
            errors.append("Serial number contains invalid characters")
        
        return errors
    
    def _validate_mac_address(self, mac_address: str) -> List[str]:
        """Validate MAC address format."""
        errors = []
        
        # Common MAC address formats
        mac_patterns = [
            r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$',  # XX:XX:XX:XX:XX:XX or XX-XX-XX-XX-XX-XX
            r'^([0-9A-Fa-f]{4}\.){2}([0-9A-Fa-f]{4})$',  # XXXX.XXXX.XXXX
        ]
        
        if not any(re.match(pattern, mac_address) for pattern in mac_patterns):
            errors.append("Invalid MAC address format. Expected format: XX:XX:XX:XX:XX:XX")
        
        return errors
    
    def _validate_ip_address(self, ip_address: str) -> List[str]:
        """Validate IP address format."""
        errors = []
        
        # IPv4 validation
        ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if re.match(ipv4_pattern, ip_address):
            octets = ip_address.split('.')
            for octet in octets:
                if int(octet) > 255:
                    errors.append(f"Invalid IP address: octet {octet} exceeds 255")
                    break
        else:
            errors.append("Invalid IPv4 address format")
        
        return errors
    
    def _validate_hostname(self, hostname: str) -> List[str]:
        """Validate hostname format."""
        errors = []
        
        if len(hostname) > 253:
            errors.append("Hostname must not exceed 253 characters")
        
        # Check hostname pattern
        hostname_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
        if not re.match(hostname_pattern, hostname):
            errors.append("Invalid hostname format")
        
        return errors
    
    def _check_for_duplicates(self, item: InventoryItem) -> List[str]:
        """Check for duplicate inventory items."""
        errors = []
        
        if item.serial_number:
            existing = self.inventory_repository.find_by_serial_number(item.serial_number)
            if existing and existing.id != item.id:
                errors.append(f"Serial number already exists: {item.serial_number}")
        
        if item.mac_address:
            existing = self.inventory_repository.find_by_mac_address(item.mac_address)
            if existing and existing.id != item.id:
                errors.append(f"MAC address already exists: {item.mac_address}")
        
        return errors
    
    def _validate_business_rules(self, item: InventoryItem) -> List[str]:
        """Validate business rules for inventory items."""
        errors = []
        
        # If source is network scan, must have IP address
        if item.source == InventoryItem.Source.NETWORK_SCAN and not item.ip_address:
            errors.append("Network scan items must have an IP address")
        
        # If source is Excel import, should have manufacturer and model
        if item.source == InventoryItem.Source.EXCEL_IMPORT:
            if not item.manufacturer:
                errors.append("Excel import items should have manufacturer")
            if not item.model:
                errors.append("Excel import items should have model")
        
        return errors
    
    def validate_bulk_inventory(self, items: List[InventoryItem]) -> Dict[str, Any]:
        """
        Validate multiple inventory items in bulk.
        Returns validation summary.
        """
        results = {
            'total': len(items),
            'valid': 0,
            'invalid': 0,
            'errors': {}
        }
        
        for item in items:
            errors = self.validate_inventory_item(item)
            if errors:
                results['invalid'] += 1
                results['errors'][str(item.id)] = errors
            else:
                results['valid'] += 1
        
        return results
