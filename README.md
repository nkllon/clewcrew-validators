# clewcrew-validators 🧠✨

**Validation components for the clewcrew hallucination detection system**

The clewcrew-validators package provides comprehensive validation capabilities for data, schemas, and business rules. It includes multiple validation strategies and a unified result format for consistent validation reporting.

## 🚀 Features

- **Base Validator**: Abstract base class with common validation functionality
- **Schema Validator**: JSON Schema and data structure validation
- **Rule Validator**: Flexible rule-based validation system
- **Data Validator**: Data type, format, and content validation
- **Validation Result**: Standardized result structure with severity levels

## 📦 Installation

```bash
# Install from PyPI
pip install clewcrew-validators

# Or install from source
git clone https://github.com/clewcrew/clewcrew-validators.git
cd clewcrew-validators
pip install -e .
```

## 🎯 Quick Start

### Basic Validation Usage

```python
from clewcrew_validators import (
    SchemaValidator, 
    RuleValidator, 
    DataValidator,
    ValidationSeverity
)

# Create validators
schema_validator = SchemaValidator()
rule_validator = RuleValidator()
data_validator = DataValidator()

# Schema validation
schema = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "number", "minimum": 0}
    },
    "required": ["name"]
}

result = await schema_validator.validate(
    {"name": "John", "age": 30}, 
    schema=schema
)

print(f"Valid: {result.is_valid}")
print(f"Issues: {len(result.issues)}")
```

### Rule-Based Validation

```python
# Add validation rules
rule_validator.add_rule("age_check", {
    "type": "range",
    "min": 18,
    "max": 65,
    "message": "Age must be between 18 and 65",
    "severity": "error"
})

rule_validator.add_rule("name_format", {
    "type": "regex",
    "pattern": r"^[A-Z][a-z]+$",
    "message": "Name must start with capital letter",
    "severity": "warning"
})

# Validate data
result = await rule_validator.validate(
    {"name": "john", "age": 16},
    rules=["age_check", "name_format"]
)

for issue in result.issues:
    print(f"{issue.severity.value}: {issue.message}")
```

### Data Format Validation

```python
# Validate email and phone
result = await data_validator.validate(
    "user@example.com",
    validators=["email", "phone"]
)

if result.is_valid:
    print("Data passed all validations")
else:
    for issue in result.get_errors():
        print(f"Error: {issue.message}")
```

## 🏗️ Architecture

```
clewcrew-validators/
├── BaseValidator          # Abstract base class
├── SchemaValidator       # JSON Schema validation
├── RuleValidator         # Rule-based validation
├── DataValidator         # Data format validation
└── ValidationResult      # Standardized results
```

## 📚 API Reference

### BaseValidator

- `validate(data, **kwargs)`: Abstract validation method
- `validate_with_timing(data, **kwargs)`: Validation with execution timing
- `configure(config)`: Configure validator settings
- `enable()/disable()`: Control validator state
- `create_issue()`: Create validation issues
- `create_success_result()`: Create success results
- `create_failure_result()`: Create failure results

### SchemaValidator

- `validate(data, schema)`: Validate against JSON schema
- `add_schema(name, schema)`: Add named schema
- `set_default_schema(schema)`: Set default schema
- `get_schema(name)`: Retrieve schema by name
- `list_schemas()`: List all schemas

### RuleValidator

- `validate(data, rules)`: Validate against rules
- `add_rule(name, rule)`: Add validation rule
- `add_rule_function(name, func)`: Add custom rule function
- `remove_rule(name)`: Remove rule
- `list_rules()`: List all rules

### DataValidator

- `validate(data, validators)`: Apply data validators
- `add_validator(name, func)`: Add custom validator
- `remove_validator(name)`: Remove validator
- `list_validators()`: List all validators

### ValidationResult

- `is_valid`: Overall validation status
- `issues`: List of validation issues
- `add_issue(issue)`: Add validation issue
- `get_errors()`: Get error-level issues
- `get_warnings()`: Get warning-level issues
- `get_summary()`: Get validation summary
- `to_dict()`: Convert to dictionary
- `merge(other)`: Merge with another result

### ValidationIssue

- `message`: Issue description
- `severity`: Issue severity level
- `field`: Field name where issue occurred
- `value`: Actual value that caused issue
- `expected`: Expected value
- `code`: Issue code for categorization
- `context`: Additional context information

### ValidationSeverity

- `INFO`: Informational messages
- `WARNING`: Warning-level issues
- `ERROR`: Error-level issues
- `CRITICAL`: Critical-level issues

## 🔌 Custom Validators

Create custom validators by extending the BaseValidator:

```python
from clewcrew_validators import BaseValidator, ValidationResult

class CustomValidator(BaseValidator):
    async def validate(self, data, **kwargs):
        # Your validation logic here
        if self._check_condition(data):
            return self.create_success_result()
        else:
            return self.create_failure_result([
                self.create_issue(
                    "Custom validation failed",
                    ValidationSeverity.ERROR,
                    code="CUSTOM_FAILURE"
                )
            ])
    
    def _check_condition(self, data):
        # Your custom logic
        return True
```

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=clewcrew_validators tests/

# Run specific test
pytest tests/test_schema_validator.py::test_basic_validation
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 Related Projects

- [clewcrew-common](https://github.com/clewcrew/clewcrew-common): Common utilities and data models
- [clewcrew-framework](https://github.com/clewcrew/clewcrew-framework): Core framework components
- [clewcrew-core](https://github.com/clewcrew/clewcrew-core): Core orchestration engine
- [clewcrew-agents](https://github.com/clewcrew/clewcrew-agents): Expert agent implementations

---

**Ready to validate with confidence using clewcrew-validators!** 🚀✨
