"""
resource.py
-----------
Resource exceptions for the Aryntra framework.

Raised when operations on external or internal resources fail.

Examples:
    - A requested record does not exist
    - A resource is temporarily unavailable
    - An operation is not permitted on the resource
    - A resource conflict prevents the operation
"""

from __future__ import annotations

from backend.core.exceptions.base import AryntraError


class ResourceError(AryntraError):
    """
    Raised when a resource operation fails.

    Attributes:
        message:        Human-readable description.
        resource_type:  Category of resource (e.g. "user", "document").
        resource_id:    Identifier of the specific resource, if known.
        code:           Optional machine-readable error code.
        detail:         Optional structured context.
    """

    def __init__(
        self,
        message: str,
        resource_type: str | None = None,
        resource_id: str | None = None,
        code: str | None = None,
        detail: dict | None = None,
    ) -> None:
        super().__init__(message=message, code=code, detail=detail)
        self.resource_type: str | None = resource_type
        self.resource_id: str | None = resource_id

    def to_dict(self) -> dict:
        base = super().to_dict()
        base["resource_type"] = self.resource_type
        base["resource_id"] = self.resource_id
        return base


class ResourceNotFoundError(ResourceError):
    """
    Raised when a requested resource does not exist.

    Example:
        raise ResourceNotFoundError(
            resource_type="user",
            resource_id="usr_123",
        )
    """

    def __init__(
        self,
        resource_type: str,
        resource_id: str | None = None,
        message: str | None = None,
        detail: dict | None = None,
    ) -> None:
        id_fragment = f" with id '{resource_id}'" if resource_id else ""
        super().__init__(
            message=message or f"{resource_type.capitalize()}{id_fragment} was not found.",
            resource_type=resource_type,
            resource_id=resource_id,
            code="RESOURCE_NOT_FOUND",
            detail=detail,
        )


class ResourceUnavailableError(ResourceError):
    """
    Raised when a resource exists but is temporarily unavailable.

    Example:
        raise ResourceUnavailableError(resource_type="database")
    """

    def __init__(
        self,
        resource_type: str,
        resource_id: str | None = None,
        message: str | None = None,
        detail: dict | None = None,
    ) -> None:
        super().__init__(
            message=message or f"{resource_type.capitalize()} is temporarily unavailable.",
            resource_type=resource_type,
            resource_id=resource_id,
            code="RESOURCE_UNAVAILABLE",
            detail=detail,
        )


class ResourceConflictError(ResourceError):
    """
    Raised when an operation cannot proceed due to a resource conflict.

    Example:
        raise ResourceConflictError(
            resource_type="user",
            resource_id="usr_123",
            reason="A user with this email already exists.",
        )
    """

    def __init__(
        self,
        resource_type: str,
        resource_id: str | None = None,
        reason: str | None = None,
        detail: dict | None = None,
    ) -> None:
        id_fragment = f" '{resource_id}'" if resource_id else ""
        reason_text = reason or f"{resource_type.capitalize()}{id_fragment} already exists."

        super().__init__(
            message=reason_text,
            resource_type=resource_type,
            resource_id=resource_id,
            code="RESOURCE_CONFLICT",
            detail=detail,
        )
