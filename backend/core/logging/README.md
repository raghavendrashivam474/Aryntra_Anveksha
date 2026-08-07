# Logging Framework

`backend/core/logging`

Reusable logging framework for all Aryntra projects.

---

# Purpose

The Logging Framework provides a centralized, reusable, and configurable logging system for all Aryntra applications.

Its objectives are to:

- Provide consistent logging across projects.
- Support both development and production environments.
- Enable structured logging for observability.
- Prevent duplicate logger configuration.
- Remain completely independent of any business domain.

The framework is responsible only for logging infrastructure.

It must never contain business logic.

---

# Architecture

```text
core/logging/
├── __init__.py          # Public API
├── factory.py           # Logger factory
├── formatters.py        # Plain & structured formatters
├── handlers.py          # Console & file handlers
└── README.md
```

---

# Responsibilities

## factory.py

Responsibilities

- Create loggers.
- Return configured logger instances.
- Prevent duplicate handlers.
- Support plain and structured logging.
- Support null loggers for testing.

Consumers should obtain loggers only through the factory.

---

## formatters.py

Responsibilities

Provide reusable log formatting.

Implement:

- PlainFormatter
- StructuredFormatter

The formatter layer should not configure handlers.

---

## handlers.py

Responsibilities

Create logging handlers.

Examples:

- Console handler
- Rotating file handler
- Null handler

Handlers should remain reusable and configurable.

---

## __init__.py

Expose the public logging API.

Consumers should simply write:

```python
from backend.core.logging import get_logger
```

without knowing the internal implementation.

---

# Usage

## Standard Logger

```python
from backend.core.logging import get_logger

logger = get_logger(__name__)

logger.debug("Debug message.")
logger.info("Application started.")
logger.warning("Approaching limit.")
logger.error("Operation failed.")
logger.critical("System failure.")
```

---

## Structured Logging

Useful for production environments.

```python
from backend.core.logging import get_logger

logger = get_logger(
    __name__,
    structured=True,
)

logger.info(
    "Request received.",
    extra={
        "path": "/api/health",
        "method": "GET",
    },
)
```

---

## File Logging

```python
logger = get_logger(
    __name__,
    log_file="logs/application.log",
)
```

---

## Null Logger

Useful during testing.

```python
from backend.core.logging import get_null_logger

logger = get_null_logger(__name__)
```

---

# Output Formats

## Plain Formatter

Development output.

```text
2026-08-07 21:45:12 [INFO] backend.api : Application started.
```

---

## Structured Formatter

Production output.

```json
{
  "timestamp": "2026-08-07T21:45:12Z",
  "level": "INFO",
  "logger": "backend.api",
  "message": "Application started.",
  "module": "api",
  "function": "start",
  "line": 42
}
```

---

# Logging Levels

Supported levels:

- DEBUG
- INFO
- WARNING
- ERROR
- CRITICAL

The framework should support configurable log levels.

---

# Design Principles

The Logging Framework follows:

- Clean Architecture
- SOLID Principles
- Single Responsibility Principle
- Reusability
- Configurability
- Structured Logging

---

# Design Constraints

The Logging Framework must remain independent of:

- Flask
- FastAPI
- Database Layer
- Decision Engine
- AI Providers
- Business Logic

Other framework modules should depend on the Logging Framework.

The Logging Framework should never depend on application-specific code.

---

# Implementation Notes

The framework should ensure:

- Calling `get_logger(__name__)` multiple times returns the same configured logger.
- Duplicate handlers are never attached.
- `logger.propagate = False` prevents duplicate root logger output.
- Rotating file handlers are supported.
- Log formatting is configurable.
- Structured logging is optional.
- Console logging is enabled by default.

---

# File Rotation

The default rotating file handler should use:

- Maximum file size: 10 MB
- Backup files retained: 5

These values should be configurable.

---

# Adding New Handlers

When introducing a new handler:

1. Implement it in `handlers.py`.
2. Keep it reusable.
3. Support formatter injection.
4. Update the factory.
5. Document the handler.
6. Add unit tests.

---

# Acceptance Criteria

The Logging Framework is considered complete when:

- Logger factory implemented.
- Console logging works.
- File logging works.
- Structured logging works.
- Duplicate handlers are prevented.
- Public API is documented.
- Unit tests pass.
- Framework remains domain agnostic.

---

# Future Enhancements

Potential future additions include:

- Async logging
- Remote log streaming
- OpenTelemetry integration
- Syslog support
- Cloud logging providers
- Request correlation IDs
- Context-aware logging

These enhancements are intentionally excluded from the initial implementation.

---

# Summary

The Logging Framework establishes a consistent, reusable logging strategy across all Aryntra projects.

Its primary goals are:

- Consistency
- Reusability
- Observability
- Maintainability
- Domain Independence

It serves as the standard logging infrastructure upon which all future Aryntra applications will build.