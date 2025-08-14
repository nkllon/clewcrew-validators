"""
Validation Result: Standardized validation result representation.

Provides consistent result structure for all validation operations.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ValidationSeverity(Enum):
    """Validation result severity levels."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ValidationIssue:
    """Individual validation issue."""

    message: str
    severity: ValidationSeverity
    field: Optional[str] = None
    value: Optional[Any] = None
    expected: Optional[Any] = None
    code: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


@dataclass
class ValidationResult:
    """Result of a validation operation."""

    is_valid: bool
    issues: List[ValidationIssue] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    validator_name: Optional[str] = None
    execution_time: Optional[float] = None

    def add_issue(self, issue: ValidationIssue) -> None:
        """Add a validation issue."""
        self.issues.append(issue)
        # Update validity based on severity
        if issue.severity in [ValidationSeverity.ERROR, ValidationSeverity.CRITICAL]:
            self.is_valid = False

    def add_issues(self, issues: List[ValidationIssue]) -> None:
        """Add multiple validation issues."""
        for issue in issues:
            self.add_issue(issue)

    def get_issues_by_severity(
        self, severity: ValidationSeverity
    ) -> List[ValidationIssue]:
        """Get issues filtered by severity."""
        return [issue for issue in self.issues if issue.severity == severity]

    def get_critical_issues(self) -> List[ValidationIssue]:
        """Get critical validation issues."""
        return self.get_issues_by_severity(ValidationSeverity.CRITICAL)

    def get_errors(self) -> List[ValidationIssue]:
        """Get error validation issues."""
        return self.get_issues_by_severity(ValidationSeverity.ERROR)

    def get_warnings(self) -> List[ValidationIssue]:
        """Get warning validation issues."""
        return self.get_issues_by_severity(ValidationSeverity.WARNING)

    def get_info_issues(self) -> List[ValidationIssue]:
        """Get info validation issues."""
        return self.get_issues_by_severity(ValidationSeverity.INFO)

    def has_critical_issues(self) -> bool:
        """Check if there are critical issues."""
        return len(self.get_critical_issues()) > 0

    def has_errors(self) -> bool:
        """Check if there are error issues."""
        return len(self.get_errors()) > 0

    def has_warnings(self) -> bool:
        """Check if there are warning issues."""
        return len(self.get_warnings()) > 0

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of validation results."""
        return {
            "is_valid": self.is_valid,
            "total_issues": len(self.issues),
            "critical_count": len(self.get_critical_issues()),
            "error_count": len(self.get_errors()),
            "warning_count": len(self.get_warnings()),
            "info_count": len(self.get_info_issues()),
            "validator_name": self.validator_name,
            "execution_time": self.execution_time,
            "timestamp": self.timestamp.isoformat(),
        }

    def to_dict(self) -> Dict[str, Any]:
        """Convert validation result to dictionary."""
        return {
            "is_valid": self.is_valid,
            "issues": [
                {
                    "message": issue.message,
                    "severity": issue.severity.value,
                    "field": issue.field,
                    "value": issue.value,
                    "expected": issue.expected,
                    "code": issue.code,
                    "context": issue.context,
                }
                for issue in self.issues
            ],
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat(),
            "validator_name": self.validator_name,
            "execution_time": self.execution_time,
        }

    def merge(self, other: "ValidationResult") -> "ValidationResult":
        """Merge another validation result into this one."""
        merged = ValidationResult(
            is_valid=self.is_valid and other.is_valid,
            metadata={**self.metadata, **other.metadata},
            timestamp=max(self.timestamp, other.timestamp),
            validator_name=(
                f"{self.validator_name}+{other.validator_name}"
                if self.validator_name and other.validator_name
                else self.validator_name or other.validator_name
            ),
        )

        merged.add_issues(self.issues)
        merged.add_issues(other.issues)

        if self.execution_time and other.execution_time:
            merged.execution_time = self.execution_time + other.execution_time

        return merged
