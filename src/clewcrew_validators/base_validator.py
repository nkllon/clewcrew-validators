"""
Base Validator: Abstract base class for all validators.

Provides common interface and functionality for validation components.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import time
import logging

from .validation_result import ValidationResult, ValidationIssue, ValidationSeverity


class BaseValidator(ABC):
    """Abstract base class for all validators."""

    def __init__(self, name: Optional[str] = None):
        self.name = name or self.__class__.__name__
        self.logger = logging.getLogger(f"{__name__}.{self.name}")
        self.enabled = True
        self.config: Dict[str, Any] = {}

    @abstractmethod
    async def validate(self, data: Any, **kwargs) -> ValidationResult:
        """Validate the given data.

        Args:
            data: The data to validate
            **kwargs: Additional validation parameters

        Returns:
            ValidationResult: The result of validation
        """
        pass

    def configure(self, config: Dict[str, Any]) -> None:
        """Configure the validator with settings.

        Args:
            config: Configuration dictionary
        """
        self.config.update(config)
        self.logger.debug(f"Validator configured with: {config}")

    def enable(self) -> None:
        """Enable the validator."""
        self.enabled = True
        self.logger.debug("Validator enabled")

    def disable(self) -> None:
        """Disable the validator."""
        self.enabled = False
        self.logger.debug("Validator disabled")

    def is_enabled(self) -> bool:
        """Check if the validator is enabled."""
        return self.enabled

    def get_config(self) -> Dict[str, Any]:
        """Get current configuration."""
        return self.config.copy()

    def get_info(self) -> Dict[str, Any]:
        """Get validator information."""
        return {
            "name": self.name,
            "class": self.__class__.__name__,
            "enabled": self.enabled,
            "config": self.config,
        }

    async def validate_with_timing(self, data: Any, **kwargs) -> ValidationResult:
        """Validate data with execution timing.

        Args:
            data: The data to validate
            **kwargs: Additional validation parameters

        Returns:
            ValidationResult: The result of validation with timing
        """
        if not self.enabled:
            return ValidationResult(
                is_valid=True,
                validator_name=self.name,
                metadata={"skipped": True, "reason": "Validator disabled"},
            )

        start_time = time.time()

        try:
            result = await self.validate(data, **kwargs)
            result.execution_time = time.time() - start_time
            result.validator_name = self.name
            return result

        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"Validation failed: {e}")

            result = ValidationResult(
                is_valid=False,
                validator_name=self.name,
                execution_time=execution_time,
                metadata={"error": str(e)},
            )

            result.add_issue(
                ValidationIssue(
                    message=f"Validation error: {e}",
                    severity=ValidationSeverity.CRITICAL,
                    code="VALIDATION_ERROR",
                )
            )

            return result

    def create_issue(
        self,
        message: str,
        severity: ValidationSeverity = ValidationSeverity.ERROR,
        field: Optional[str] = None,
        value: Optional[Any] = None,
        expected: Optional[Any] = None,
        code: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> ValidationIssue:
        """Create a validation issue.

        Args:
            message: Issue description
            severity: Issue severity level
            field: Field name where issue occurred
            value: Actual value that caused issue
            expected: Expected value
            code: Issue code for categorization
            context: Additional context information

        Returns:
            ValidationIssue: The created issue
        """
        return ValidationIssue(
            message=message,
            severity=severity,
            field=field,
            value=value,
            expected=expected,
            code=code,
            context=context,
        )

    def create_success_result(
        self, metadata: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """Create a successful validation result.

        Args:
            metadata: Additional metadata

        Returns:
            ValidationResult: Success result
        """
        return ValidationResult(
            is_valid=True, validator_name=self.name, metadata=metadata or {}
        )

    def create_failure_result(
        self, issues: list, metadata: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """Create a failed validation result.

        Args:
            issues: List of validation issues
            metadata: Additional metadata

        Returns:
            ValidationResult: Failure result
        """
        result = ValidationResult(
            is_valid=False, validator_name=self.name, metadata=metadata or {}
        )
        result.add_issues(issues)
        return result
