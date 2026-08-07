"""
validation.py
-------------
Validation exceptions for the Aryntra framework.

Raised when input data fails validation checks.

Examples:
    - A required field is missing
    - A field value is outside an acceptable range
    - A string does not match an expected format
    - A collection contains unexpected items
"""

from __future__ import annotations

from backend.core.exceptions.base import AryntraError


class ValidationError(AryntraError):
    """
    Raised when input data fails validation.

    Attributes:
        message:    Human-readable description.
        code:       Optional machine-readable error code.
        field:      Name of the field that failed validation.
        detail:     Optional structured context.

    Example:
        raise ValidationError(
            message="Email address is not valid.",
            field="email",
            code="INVALID_EMAIL",
        )
    """

    def __init__(
        self,
        message: str,
        field: str | None = None,
        code: str | None = None,
        detail: dict | None = None,
    ) -> None:
        super().__init__(message=message, code=code, detail=detail)
        self.field: str | None = field

    def to_dict(self) -> dict:
        base = super().to_dict()
        base["field"] = self.field
        return base


class MissingFieldError(ValidationError):
    """
    Raised when a required field is absent or empty.

    Example:
        raise MissingFieldError(field="username")
    """

    def __init__(
        self,
        field: str,
        message: str | None = None,
        detail: dict | None = None,
    ) -> None:
        super().__init__(
            message=message or f"Required field '{field}' is missing or empty.",
            field=field,
            code="MISSING_FIELD",
            detail=detail,
        )


class InvalidValueError(ValidationError):
    """
    Raised when a field contains an unacceptable value.

    Example:
        raise InvalidValueError(
            field="age",
            value=-1,
            reason="Age must be a positive integer.",
        )
    """

    def __init__(
        self,
        field: str,
        value: object = None,
        reason: str | None = None,
        detail: dict | None = None,
    ) -> None:
        reason_text = reason or f"Value '{value}' is not acceptable for field '{field}'."

        super().__init__(
            message=reason_text,
            field=field,
            code="INVALID_VALUE",
            detail=detail or {"value": str(value)},
        )

        self.value = value
