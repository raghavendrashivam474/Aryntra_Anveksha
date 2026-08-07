"""
validators.py
-------------
Generic, reusable validation functions.

All validators follow a consistent contract:
    - Accept a value and optional parameters
    - Return True if valid
    - Return False if invalid
    - Never raise exceptions (callers decide how to handle failures)

No domain-specific validation belongs here.
"""

from __future__ import annotations

import re


# ---------------------------------------------------------------------------
# String validators
# ---------------------------------------------------------------------------

def is_non_empty_string(value: object) -> bool:
    """Return True if value is a non-empty, non-whitespace string."""
    return isinstance(value, str) and len(value.strip()) > 0


def is_within_length(value: str, min_length: int = 0, max_length: int = 255) -> bool:
    """Return True if string length is within [min_length, max_length]."""
    return min_length <= len(value) <= max_length


def matches_pattern(value: str, pattern: str) -> bool:
    """Return True if value matches the given regex pattern."""
    return bool(re.fullmatch(pattern, value))


def is_valid_email(value: str) -> bool:
    """
    Return True if value is a structurally valid email address.

    This is a structural check — it does not verify the address exists.
    """
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    return isinstance(value, str) and bool(re.fullmatch(pattern, value.strip()))


def is_valid_url(value: str) -> bool:
    """Return True if value is a structurally valid HTTP or HTTPS URL."""
    pattern = r"^https?://[^\s/$.?#].[^\s]*$"
    return isinstance(value, str) and bool(re.match(pattern, value.strip()))


def is_valid_semantic_version(value: str) -> bool:
    """Return True if value follows semantic versioning: MAJOR.MINOR.PATCH."""
    pattern = r"^\d+\.\d+\.\d+$"
    return isinstance(value, str) and bool(re.fullmatch(pattern, value.strip()))


# ---------------------------------------------------------------------------
# Numeric validators
# ---------------------------------------------------------------------------

def is_positive_integer(value: object) -> bool:
    """Return True if value is an integer greater than zero."""
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def is_non_negative_integer(value: object) -> bool:
    """Return True if value is an integer greater than or equal to zero."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def is_within_range(value: int | float, minimum: int | float, maximum: int | float) -> bool:
    """Return True if value is within [minimum, maximum] inclusive."""
    return minimum <= value <= maximum


# ---------------------------------------------------------------------------
# Collection validators
# ---------------------------------------------------------------------------

def is_non_empty_collection(value: object) -> bool:
    """Return True if value is a non-empty list, tuple, set, or dict."""
    return isinstance(value, (list, tuple, set, dict)) and len(value) > 0


def contains_only(value: list, allowed: set) -> bool:
    """Return True if every item in value is within the allowed set."""
    return all(item in allowed for item in value)
