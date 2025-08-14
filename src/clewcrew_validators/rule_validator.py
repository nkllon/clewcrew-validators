"""
Rule Validator: Rule-based validation system.

Provides flexible rule-based validation with custom rule definitions.
"""

from typing import Any, Dict, Optional, Callable
import re

from .base_validator import BaseValidator
from .validation_result import ValidationResult, ValidationIssue, ValidationSeverity


class RuleValidator(BaseValidator):
    """Validator for rule-based validation."""

    def __init__(self, name: Optional[str] = None):
        super().__init__(name)
        self.rules: Dict[str, Dict[str, Any]] = {}
        self.rule_functions: Dict[str, Callable] = {}

    async def validate(self, data: Any, **kwargs) -> ValidationResult:
        """Validate data against defined rules.

        Args:
            data: The data to validate
            **kwargs: Additional parameters including 'rules' or 'rule_names'

        Returns:
            ValidationResult: The validation result
        """
        rules = kwargs.get("rules") or kwargs.get("rule_names")

        if not rules:
            return self.create_failure_result(
                [
                    self.create_issue(
                        "No rules provided for validation",
                        ValidationSeverity.ERROR,
                        code="NO_RULES",
                    )
                ]
            )

        if isinstance(rules, str):
            rules = [rules]

        issues = []

        for rule_name in rules:
            if rule_name not in self.rules:
                issues.append(
                    self.create_issue(
                        f"Rule '{rule_name}' not found",
                        ValidationSeverity.ERROR,
                        code="RULE_NOT_FOUND",
                    )
                )
                continue

            rule = self.rules[rule_name]
            rule_result = self._apply_rule(data, rule)
            if rule_result:
                issues.append(rule_result)

        if issues:
            return self.create_failure_result(issues)
        else:
            return self.create_success_result(
                {"rules_validated": len(rules), "rule_names": rules}
            )

    def _apply_rule(self, data: Any, rule: Dict[str, Any]) -> Optional[ValidationIssue]:
        """Apply a single rule to data."""
        rule_type = rule.get("type", "custom")

        if rule_type == "regex":
            return self._apply_regex_rule(data, rule)
        elif rule_type == "range":
            return self._apply_range_rule(data, rule)
        elif rule_type == "length":
            return self._apply_length_rule(data, rule)
        elif rule_type == "custom":
            return self._apply_custom_rule(data, rule)
        else:
            return self.create_issue(
                f"Unknown rule type: {rule_type}",
                ValidationSeverity.ERROR,
                code="UNKNOWN_RULE_TYPE",
            )

    def _apply_regex_rule(
        self, data: Any, rule: Dict[str, Any]
    ) -> Optional[ValidationIssue]:
        """Apply regex rule."""
        if not isinstance(data, str):
            return None

        pattern = rule.get("pattern")
        if not pattern:
            return None

        if not re.match(pattern, data):
            return self.create_issue(
                rule.get("message", f"Value does not match pattern: {pattern}"),
                ValidationSeverity(rule.get("severity", "error")),
                value=data,
                expected=pattern,
                code="REGEX_MISMATCH",
            )
        return None

    def _apply_range_rule(
        self, data: Any, rule: Dict[str, Any]
    ) -> Optional[ValidationIssue]:
        """Apply range rule."""
        if not isinstance(data, (int, float)):
            return None

        min_val = rule.get("min")
        max_val = rule.get("max")

        if min_val is not None and data < min_val:
            return self.create_issue(
                rule.get("message", f"Value {data} is below minimum {min_val}"),
                ValidationSeverity(rule.get("severity", "error")),
                value=data,
                expected=f">= {min_val}",
                code="BELOW_MINIMUM",
            )

        if max_val is not None and data > max_val:
            return self.create_issue(
                rule.get("message", f"Value {data} is above maximum {max_val}"),
                ValidationSeverity(rule.get("severity", "error")),
                value=data,
                expected=f"<= {max_val}",
                code="ABOVE_MAXIMUM",
            )

        return None

    def _apply_length_rule(
        self, data: Any, rule: Dict[str, Any]
    ) -> Optional[ValidationIssue]:
        """Apply length rule."""
        if not hasattr(data, "__len__"):
            return None

        length = len(data)
        min_len = rule.get("min_length")
        max_len = rule.get("max_length")

        if min_len is not None and length < min_len:
            return self.create_issue(
                rule.get("message", f"Length {length} is below minimum {min_len}"),
                ValidationSeverity(rule.get("severity", "error")),
                value=length,
                expected=f">= {min_len}",
                code="LENGTH_BELOW_MINIMUM",
            )

        if max_len is not None and length > max_len:
            return self.create_issue(
                rule.get("message", f"Length {length} is above maximum {max_len}"),
                ValidationSeverity(rule.get("severity", "error")),
                value=length,
                expected=f"<= {max_len}",
                code="LENGTH_ABOVE_MAXIMUM",
            )

        return None

    def _apply_custom_rule(
        self, data: Any, rule: Dict[str, Any]
    ) -> Optional[ValidationIssue]:
        """Apply custom rule."""
        rule_name = rule.get("name")
        if rule_name in self.rule_functions:
            try:
                result = self.rule_functions[rule_name](data, rule)
                if result is False:
                    return self.create_issue(
                        rule.get("message", f"Custom rule '{rule_name}' failed"),
                        ValidationSeverity(rule.get("severity", "error")),
                        value=data,
                        code="CUSTOM_RULE_FAILED",
                    )
            except Exception as e:
                return self.create_issue(
                    f"Custom rule '{rule_name}' error: {e}",
                    ValidationSeverity.CRITICAL,
                    value=data,
                    code="CUSTOM_RULE_ERROR",
                )
        return None

    def add_rule(self, name: str, rule: Dict[str, Any]) -> None:
        """Add a validation rule.

        Args:
            name: Rule name
            rule: Rule definition
        """
        self.rules[name] = rule
        self.logger.info(f"Added rule: {name}")

    def add_rule_function(self, name: str, func: Callable) -> None:
        """Add a custom rule function.

        Args:
            name: Rule name
            func: Rule function
        """
        self.rule_functions[name] = func
        self.logger.info(f"Added rule function: {name}")

    def remove_rule(self, name: str) -> bool:
        """Remove a rule.

        Args:
            name: Rule name to remove

        Returns:
            True if rule was removed, False if not found
        """
        if name in self.rules:
            del self.rules[name]
            self.logger.info(f"Removed rule: {name}")
            return True
        return False

    def list_rules(self) -> list:
        """List all available rule names.

        Returns:
            List of rule names
        """
        return list(self.rules.keys())
