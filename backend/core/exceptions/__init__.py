"""
backend.core.exceptions
-----------------------
Public exception API for the Aryntra framework.

Usage:
    from backend.core.exceptions import AryntraError
    from backend.core.exceptions import ValidationError, MissingFieldError
    from backend.core.exceptions import ConfigurationError
    from backend.core.exceptions import ResourceNotFoundError

Exception Hierarchy:

    AryntraError                        (base.py)
    ├── ValidationError                 (validation.py)
    │   ├── MissingFieldError
    │   └── InvalidValueError
    ├── ConfigurationError              (configuration.py)
    │   ├── MissingConfigurationError
    │   └── InvalidConfigurationError
    └── ResourceError                   (resource.py)
        ├── ResourceNotFoundError
        ├── ResourceUnavailableError
        └── ResourceConflictError
"""

from __future__ import annotations

from backend.core.exceptions.base import AryntraError
from backend.core.exceptions.configuration import (
    ConfigurationError,
    InvalidConfigurationError,
    MissingConfigurationError,
)
from backend.core.exceptions.resource import (
    ResourceConflictError,
    ResourceError,
    ResourceNotFoundError,
    ResourceUnavailableError,
)
from backend.core.exceptions.validation import (
    InvalidValueError,
    MissingFieldError,
    ValidationError,
)

__all__ = [
    # Base
    "AryntraError",
    # Validation
    "ValidationError",
    "MissingFieldError",
    "InvalidValueError",
    # Configuration
    "ConfigurationError",
    "MissingConfigurationError",
    "InvalidConfigurationError",
    # Resource
    "ResourceError",
    "ResourceNotFoundError",
    "ResourceUnavailableError",
    "ResourceConflictError",
]
