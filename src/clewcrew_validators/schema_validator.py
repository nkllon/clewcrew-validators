"""
Schema Validator: JSON Schema and data structure validation.

Provides schema-based validation using multiple validation libraries.
"""

from typing import Any, Dict, Optional

from .base_validator import BaseValidator
from .validation_result import ValidationResult, ValidationSeverity


class SchemaValidator(BaseValidator):
    """Validator for JSON Schema and data structure validation."""

    def __init__(self, name: Optional[str] = None):
        super().__init__(name)
        self.schemas: Dict[str, Any] = {}
        self.default_schema: Optional[Any] = None

    async def validate(self, data: Any, **kwargs) -> ValidationResult:
        """Validate data against a schema.

        Args:
            data: The data to validate
            **kwargs: Additional parameters including 'schema' or 'schema_name'

        Returns:
            ValidationResult: The validation result
        """
        schema = kwargs.get("schema") or kwargs.get("schema_name")

        if not schema:
            if self.default_schema:
                schema = self.default_schema
            else:
                return self.create_failure_result(
                    [
                        self.create_issue(
                            "No schema provided for validation",
                            ValidationSeverity.ERROR,
                            code="NO_SCHEMA",
                        )
                    ]
                )

        try:
            if isinstance(schema, str):
                # Schema name provided
                if schema in self.schemas:
                    schema = self.schemas[schema]
                else:
                    return self.create_failure_result(
                        [
                            self.create_issue(
                                f"Schema '{schema}' not found",
                                ValidationSeverity.ERROR,
                                code="SCHEMA_NOT_FOUND",
                            )
                        ]
                    )

            # Use jsonschema for validation
            try:
                import jsonschema

                jsonschema.validate(data, schema)
                return self.create_success_result(
                    {"schema_validated": True, "schema_type": "jsonschema"}
                )
            except ImportError:
                # Fallback to basic validation
                return self._basic_validation(data, schema)

        except Exception as e:
            return self.create_failure_result(
                [
                    self.create_issue(
                        f"Schema validation failed: {e}",
                        ValidationSeverity.ERROR,
                        code="SCHEMA_VALIDATION_ERROR",
                    )
                ]
            )

    def _basic_validation(self, data: Any, schema: Dict[str, Any]) -> ValidationResult:
        """Basic validation when jsonschema is not available."""
        issues = []

        if "type" in schema:
            expected_type = schema["type"]
            if expected_type == "object" and not isinstance(data, dict):
                issues.append(
                    self.create_issue(
                        f"Expected object, got {type(data).__name__}",
                        ValidationSeverity.ERROR,
                        value=data,
                        expected=expected_type,
                        code="TYPE_MISMATCH",
                    )
                )
            elif expected_type == "array" and not isinstance(data, list):
                issues.append(
                    self.create_issue(
                        f"Expected array, got {type(data).__name__}",
                        ValidationSeverity.ERROR,
                        value=data,
                        expected=expected_type,
                        code="TYPE_MISMATCH",
                    )
                )
            elif expected_type == "string" and not isinstance(data, str):
                issues.append(
                    self.create_issue(
                        f"Expected string, got {type(data).__name__}",
                        ValidationSeverity.ERROR,
                        value=data,
                        expected=expected_type,
                        code="TYPE_MISMATCH",
                    )
                )
            elif expected_type == "number" and not isinstance(data, (int, float)):
                issues.append(
                    self.create_issue(
                        f"Expected number, got {type(data).__name__}",
                        ValidationSeverity.ERROR,
                        value=data,
                        expected=expected_type,
                        code="TYPE_MISMATCH",
                    )
                )

        if "required" in schema and isinstance(data, dict):
            for field in schema["required"]:
                if field not in data:
                    issues.append(
                        self.create_issue(
                            f"Required field '{field}' missing",
                            ValidationSeverity.ERROR,
                            field=field,
                            code="REQUIRED_FIELD_MISSING",
                        )
                    )

        if issues:
            return self.create_failure_result(issues)
        else:
            return self.create_success_result(
                {"schema_validated": True, "schema_type": "basic"}
            )

    def add_schema(self, name: str, schema: Dict[str, Any]) -> None:
        """Add a named schema.

        Args:
            name: Schema name
            schema: Schema definition
        """
        self.schemas[name] = schema
        self.logger.info(f"Added schema: {name}")

    def set_default_schema(self, schema: Dict[str, Any]) -> None:
        """Set the default schema for validation.

        Args:
            schema: Schema definition
        """
        self.default_schema = schema
        self.logger.info("Default schema set")

    def get_schema(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a schema by name.

        Args:
            name: Schema name

        Returns:
            Schema definition or None if not found
        """
        return self.schemas.get(name)

    def list_schemas(self) -> list:
        """List all available schema names.

        Returns:
            List of schema names
        """
        return list(self.schemas.keys())

    def remove_schema(self, name: str) -> bool:
        """Remove a schema.

        Args:
            name: Schema name to remove

        Returns:
            True if schema was removed, False if not found
        """
        if name in self.schemas:
            del self.schemas[name]
            self.logger.info(f"Removed schema: {name}")
            return True
        return False
