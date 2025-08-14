"""
Data Validator: Comprehensive data validation system.

Provides data type, format, and content validation capabilities.
"""

from typing import Any, Dict, Optional
import re
from datetime import datetime

from .base_validator import BaseValidator
from .validation_result import ValidationResult, ValidationSeverity


class DataValidator(BaseValidator):
    """Validator for data type, format, and content validation."""

    def __init__(self, name: Optional[str] = None):
        super().__init__(name)
        self.validators: Dict[str, callable] = {}
        self._setup_default_validators()

    def _setup_default_validators(self) -> None:
        """Setup default validation functions."""
        self.validators.update(
            {
                "email": self._validate_email,
                "url": self._validate_url,
                "phone": self._validate_phone,
                "date": self._validate_date,
                "ip_address": self._validate_ip_address,
                "credit_card": self._validate_credit_card,
                "uuid": self._validate_uuid,
            }
        )

    async def validate(self, data: Any, **kwargs) -> ValidationResult:
        """Validate data using specified validators.

        Args:
            data: The data to validate
            **kwargs: Additional parameters including 'validators' or 'validator_names'

        Returns:
            ValidationResult: The validation result
        """
        validators = kwargs.get("validators") or kwargs.get("validator_names")

        if not validators:
            return self.create_failure_result(
                [
                    self.create_issue(
                        "No validators specified",
                        ValidationSeverity.ERROR,
                        code="NO_VALIDATORS",
                    )
                ]
            )

        if isinstance(validators, str):
            validators = [validators]

        issues = []

        for validator_name in validators:
            if validator_name not in self.validators:
                issues.append(
                    self.create_issue(
                        f"Validator '{validator_name}' not found",
                        ValidationSeverity.ERROR,
                        code="VALIDATOR_NOT_FOUND",
                    )
                )
                continue

            validator_func = self.validators[validator_name]
            try:
                if not validator_func(data):
                    issues.append(
                        self.create_issue(
                            f"Data failed validation for '{validator_name}'",
                            ValidationSeverity.ERROR,
                            value=data,
                            code=f"VALIDATION_FAILED_{validator_name.upper()}",
                        )
                    )
            except Exception as e:
                issues.append(
                    self.create_issue(
                        f"Validator '{validator_name}' error: {e}",
                        ValidationSeverity.CRITICAL,
                        value=data,
                        code="VALIDATOR_ERROR",
                    )
                )

        if issues:
            return self.create_failure_result(issues)
        else:
            return self.create_success_result(
                {"validators_applied": len(validators), "validator_names": validators}
            )

    def _validate_email(self, data: Any) -> bool:
        """Validate email format."""
        if not isinstance(data, str):
            return False

        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return bool(re.match(pattern, data))

    def _validate_url(self, data: Any) -> bool:
        """Validate URL format."""
        if not isinstance(data, str):
            return False

        pattern = r"^https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?$"
        return bool(re.match(pattern, data))

    def _validate_phone(self, data: Any) -> bool:
        """Validate phone number format."""
        if not isinstance(data, str):
            return False

        # Remove common separators
        cleaned = re.sub(r"[\s\-\(\)\.]", "", data)
        pattern = r"^\+?1?\d{9,15}$"
        return bool(re.match(pattern, cleaned))

    def _validate_date(self, data: Any) -> bool:
        """Validate date format."""
        if isinstance(data, datetime):
            return True

        if not isinstance(data, str):
            return False

        # Try common date formats
        formats = [
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%d/%m/%Y",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S",
        ]

        for fmt in formats:
            try:
                datetime.strptime(data, fmt)
                return True
            except ValueError:
                continue

        return False

    def _validate_ip_address(self, data: Any) -> bool:
        """Validate IP address format."""
        if not isinstance(data, str):
            return False

        # IPv4 pattern
        ipv4_pattern = r"^(\d{1,3}\.){3}\d{1,3}$"
        if re.match(ipv4_pattern, data):
            parts = data.split(".")
            return all(0 <= int(part) <= 255 for part in parts)

        # IPv6 pattern (simplified)
        ipv6_pattern = r"^([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}$"
        return bool(re.match(ipv6_pattern, data))

    def _validate_credit_card(self, data: Any) -> bool:
        """Validate credit card number using Luhn algorithm."""
        if not isinstance(data, str):
            return False

        # Remove spaces and dashes
        cleaned = re.sub(r"[\s\-]", "", data)

        if not cleaned.isdigit():
            return False

        if len(cleaned) < 13 or len(cleaned) > 19:
            return False

        # Luhn algorithm
        total = 0
        reverse_digits = cleaned[::-1]

        for i, digit in enumerate(reverse_digits):
            d = int(digit)
            if i % 2 == 1:
                d *= 2
                if d > 9:
                    d -= 9
            total += d

        return total % 10 == 0

    def _validate_uuid(self, data: Any) -> bool:
        """Validate UUID format."""
        if not isinstance(data, str):
            return False

        pattern = r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
        return bool(re.match(pattern, data.lower()))

    def add_validator(self, name: str, validator_func: callable) -> None:
        """Add a custom validator function.

        Args:
            name: Validator name
            validator_func: Validation function
        """
        self.validators[name] = validator_func
        self.logger.info(f"Added validator: {name}")

    def remove_validator(self, name: str) -> bool:
        """Remove a validator.

        Args:
            name: Validator name to remove

        Returns:
            True if validator was removed, False if not found
        """
        if name in self.validators and name not in [
            "email",
            "url",
            "phone",
            "date",
            "ip_address",
            "credit_card",
            "uuid",
        ]:
            del self.validators[name]
            self.logger.info(f"Removed validator: {name}")
            return True
        return False

    def list_validators(self) -> list:
        """List all available validator names.

        Returns:
            List of validator names
        """
        return list(self.validators.keys())

    def get_validator_info(self, name: str) -> Optional[Dict[str, Any]]:
        """Get information about a validator.

        Args:
            name: Validator name

        Returns:
            Validator information or None if not found
        """
        if name in self.validators:
            return {
                "name": name,
                "function": self.validators[name].__name__,
                "builtin": name
                in [
                    "email",
                    "url",
                    "phone",
                    "date",
                    "ip_address",
                    "credit_card",
                    "uuid",
                ],
            }
        return None
