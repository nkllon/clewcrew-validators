"""
clewcrew-validators: Validation components for the clewcrew hallucination detection system.

This package provides comprehensive validation capabilities including:
- Schema validation
- Data validation
- Rule-based validation
- Custom validation rules
- Validation result reporting
"""

from .base_validator import BaseValidator
from .schema_validator import SchemaValidator
from .rule_validator import RuleValidator
from .data_validator import DataValidator
from .validation_result import ValidationResult

__version__ = "0.1.0"
__all__ = [
    "BaseValidator",
    "SchemaValidator",
    "RuleValidator",
    "DataValidator",
    "ValidationResult",
]
