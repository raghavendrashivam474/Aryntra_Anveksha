"""
parsers.py
----------
Generic, reusable parsing functions.

All parsers follow a consistent contract:
    - Accept raw input (typically string)
    - Return a typed value on success
    - Return a provided default on failure
    - Never raise exceptions

No domain-specific parsing belongs here.
"""

from __future__ import annotations

from typing import TypeVar

T = TypeVar("T")


def parse_int(value: object, default: int = 0) -> int:
    """
    Parse value to integer.

    Args:
        value:   Input to parse.
        default: Value returned if parsing fails.

    Returns:
        Parsed integer or default.
    """
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def parse_float(value: object, default: float = 0.0) -> float:
    """
    Parse value to float.

    Args:
        value:   Input to parse.
        default: Value returned if parsing fails.

    Returns:
        Parsed float or default.
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def parse_bool(value: object, default: bool = False) -> bool:
    """
    Parse value to boolean.

    Truthy strings : "true", "1", "yes", "on"
    Falsy strings  : "false", "0", "no", "off", ""
    Non-string     : bool(value)

    Args:
        value:   Input to parse.
        default: Value returned if parsing is ambiguous.

    Returns:
        Parsed boolean or default.
    """
    if isinstance(value, bool):
        return value

    if isinstance(value, int):
        return bool(value)

    if isinstance(value, str):
        normalised = value.strip().lower()

        if normalised in {"true", "1", "yes", "on"}:
            return True

        if normalised in {"false", "0", "no", "off", ""}:
            return False

    return default


def parse_list(
    value: str,
    delimiter: str = ",",
    strip_items: bool = True,
    skip_empty: bool = True,
) -> list[str]:
    """
    Parse a delimited string into a list of strings.

    Args:
        value:       Input string to split.
        delimiter:   Separator character. Default comma.
        strip_items: Strip whitespace from each item. Default True.
        skip_empty:  Exclude empty strings. Default True.

    Returns:
        List of strings.

    Example:
        parse_list("a, b, c") == ["a", "b", "c"]
        parse_list("x||y||z", delimiter="||") == ["x", "y", "z"]
    """
    if not isinstance(value, str):
        return []

    items = value.split(delimiter)

    if strip_items:
        items = [item.strip() for item in items]

    if skip_empty:
        items = [item for item in items if item]

    return items


def parse_optional(value: object, default: T | None = None) -> T | None:
    """
    Return value if it is not None and not an empty string.
    Otherwise return default.

    Args:
        value:   Input to evaluate.
        default: Fallback value.

    Returns:
        value or default.
    """
    if value is None:
        return default

    if isinstance(value, str) and not value.strip():
        return default

    return value
