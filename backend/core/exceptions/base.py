"""
base.py
-------
Base exception for the Aryntra framework.

All framework exceptions inherit from AryntraError.

This allows consuming code to catch all framework exceptions
with a single except clause:

    try:
        ...
    except AryntraError as exc:
        handle(exc)

Design:
    - Every exception carries a human-readable message
    - Every exception carries an optional error code
    - Every exception carries optional contextual detail
    - The hierarchy is shallow — one base, category subclasses
"""

from __future__ import annotations


class AryntraError(Exception):
    """
    Root exception for all Aryntra framework errors.

    All framework-raised exceptions inherit from this class.
    Application code should never raise AryntraError directly —
    always raise a specific subclass.

    Attributes:
        message:    Human-readable description of the error.
        code:       Optional machine-readable error code.
        detail:     Optional structured context for debugging.
    """

    def __init__(
        self,
        message: str,
        code: str | None = None,
        detail: dict | None = None,
    ) -> None:
        super().__init__(message)

        self.message: str = message
        self.code: str | None = code
        self.detail: dict | None = detail or {}

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"message={self.message!r}, "
            f"code={self.code!r}, "
            f"detail={self.detail!r})"
        )

    def __str__(self) -> str:
        parts = [self.message]

        if self.code:
            parts.append(f"[{self.code}]")

        return " ".join(parts)

    def to_dict(self) -> dict:
        """
        Serialise the exception to a dictionary.

        Useful for API error responses and structured logging.

        Returns:
            Dictionary representation of the exception.
        """
        return {
            "error": self.__class__.__name__,
            "message": self.message,
            "code": self.code,
            "detail": self.detail,
        }
