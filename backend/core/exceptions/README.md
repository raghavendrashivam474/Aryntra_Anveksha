# Exception Framework

`backend/core/exceptions`

Reusable exception hierarchy for all Aryntra projects.

---

# Purpose

The Exception Framework provides a standardized, reusable hierarchy of exceptions for all Aryntra applications.

Its objectives are to:

- Provide consistent error handling across projects.
- Improve debugging and observability.
- Enable structured error responses.
- Remain completely independent of any application domain.

This framework contains **framework-level exceptions only**.

Business-specific exceptions should be implemented within the consuming application.

---

# Architecture

```text
core/exceptions/
├── __init__.py
├── base.py
├── validation.py
├── configuration.py
├── resource.py
└── README.md
```

---

# Exception Hierarchy

```text
AryntraError
├── ValidationError
│   ├── MissingFieldError
│   └── InvalidValueError
│
├── ConfigurationError
│   ├── MissingConfigurationError
│   └── InvalidConfigurationError
│
└── ResourceError
    ├── ResourceNotFoundError
    ├── ResourceUnavailableError
    └── ResourceConflictError
```

---

# Responsibilities

## base.py

Contains the root framework exception.

Responsibilities

- Base exception class
- Error code
- Error message
- Additional details
- Dictionary serialization

Every framework exception must inherit from `AryntraError`.

---

## validation.py

Contains reusable validation exceptions.

Examples

- MissingFieldError
- InvalidValueError

---

## configuration.py

Contains configuration-related exceptions.

Examples

- MissingConfigurationError
- InvalidConfigurationError

---

## resource.py

Contains generic resource exceptions.

Examples

- ResourceNotFoundError
- ResourceUnavailableError
- ResourceConflictError

These exceptions are intentionally generic and should remain independent of any business domain.

---

# Usage

## Catch All Framework Exceptions

```python
from backend.core.exceptions import AryntraError

try:
    run()
except AryntraError as exc:
    print(exc.message)
```

---

## Validation Errors

```python
from backend.core.exceptions import (
    MissingFieldError,
    InvalidValueError,
)

raise MissingFieldError(field="email")

raise InvalidValueError(
    field="age",
    value=-1,
    reason="Age must be positive."
)
```

---

## Configuration Errors

```python
from backend.core.exceptions import MissingConfigurationError

raise MissingConfigurationError(
    key="SECRET_KEY"
)
```

---

## Resource Errors

```python
from backend.core.exceptions import (
    ResourceNotFoundError,
    ResourceConflictError,
)

raise ResourceNotFoundError(
    resource_type="user",
    resource_id="usr_123"
)

raise ResourceConflictError(
    resource_type="user",
    reason="Email already exists."
)
```

---

## Serialisation

Every framework exception should support serialization.

```python
exc = ResourceNotFoundError(
    resource_type="document",
    resource_id="doc_456",
)

print(exc.to_dict())
```

Example output:

```python
{
    "error": "ResourceNotFoundError",
    "message": "Document with id 'doc_456' was not found.",
    "code": "RESOURCE_NOT_FOUND",
    "detail": {},
    "resource_type": "document",
    "resource_id": "doc_456"
}
```

---

# Error Codes

| Exception | Error Code |
|-----------|------------|
| MissingFieldError | `MISSING_FIELD` |
| InvalidValueError | `INVALID_VALUE` |
| MissingConfigurationError | `MISSING_CONFIGURATION` |
| InvalidConfigurationError | `INVALID_CONFIGURATION` |
| ResourceNotFoundError | `RESOURCE_NOT_FOUND` |
| ResourceUnavailableError | `RESOURCE_UNAVAILABLE` |
| ResourceConflictError | `RESOURCE_CONFLICT` |

---

# Design Principles

The Exception Framework follows:

- Clean Architecture
- SOLID Principles
- Domain Independence
- Explicit Error Hierarchy
- Structured Error Responses
- Serialization Support

---

# Design Constraints

The Exception Framework must remain independent of:

- Flask
- FastAPI
- Database Layer
- Configuration Framework
- Decision Engine
- AI Providers
- Business Logic

Other modules should depend on the Exception Framework.

The Exception Framework should never depend on them.

---

# Adding New Exceptions

When introducing a new exception:

1. Determine the correct parent exception.
2. Implement the exception in the appropriate module.
3. Assign a unique error code.
4. Implement `to_dict()` compatibility.
5. Export it through `__init__.py`.
6. Document it in this README.
7. Add unit tests.

---

# Acceptance Criteria

The Exception Framework is considered complete when:

- All exceptions inherit from `AryntraError`.
- Every exception has a meaningful message.
- Every exception exposes a unique error code.
- Every exception supports serialization.
- Public API is documented.
- Unit tests pass.
- The framework remains domain agnostic.

---

# Future Enhancements

Potential future additions include:

- HTTP status code mapping
- Exception chaining
- Localization support
- Error telemetry integration
- Stack trace filtering
- Error categorization

These enhancements are intentionally excluded from the initial implementation.

---

# Summary

The Exception Framework establishes a consistent, reusable error handling strategy across all Aryntra projects.

Its primary goals are:

- Consistency
- Reusability
- Maintainability
- Clear diagnostics
- Domain independence

It serves as the foundation upon which application-specific exception hierarchies can be built.