"""
converters.py
-------------
Generic, reusable conversion functions.

Converters transform a value from one type or format to another.
They are distinct from parsers: parsers handle raw/untyped input,
converters handle typed input that needs reformatting.

No domain-specific conversions belong here.
"""

from __future__ import annotations

import re


def to_snake_case(value: str) -> str:
    """
    Convert a CamelCase or PascalCase string to snake_case.

    Examples:
        "CamelCase"      -> "camel_case"
        "HTTPSRequest"   -> "https_request"
        "already_snake"  -> "already_snake"
    """
    step1 = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", value)
    step2 = re.sub(r"([a-z\d])([A-Z])", r"\1_\2", step1)
    return step2.lower()


def to_camel_case(value: str) -> str:
    """
    Convert a snake_case string to camelCase.

    Examples:
        "snake_case"        -> "snakeCase"
        "hello_world_foo"   -> "helloWorldFoo"
        "already"           -> "already"
    """
    parts = value.split("_")
    return parts[0].lower() + "".join(word.capitalize() for word in parts[1:])


def to_pascal_case(value: str) -> str:
    """
    Convert a snake_case string to PascalCase.

    Examples:
        "snake_case"    -> "SnakeCase"
        "hello_world"   -> "HelloWorld"
    """
    return "".join(word.capitalize() for word in value.split("_"))


def bytes_to_human(num_bytes: int) -> str:
    """
    Convert a byte count to a human-readable string.

    Examples:
        1024           -> "1.0 KB"
        1048576        -> "1.0 MB"
        1073741824     -> "1.0 GB"
    """
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(num_bytes) < 1024.0:
            return f"{num_bytes:.1f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.1f} PB"


def truncate(value: str, max_length: int, suffix: str = "...") -> str:
    """
    Truncate a string to max_length, appending suffix if truncated.

    Args:
        value:      String to truncate.
        max_length: Maximum total length including suffix.
        suffix:     String appended when truncation occurs.

    Returns:
        Original string if within max_length, truncated string otherwise.

    Example:
        truncate("Hello, world!", max_length=8) == "Hello..."
    """
    if len(value) <= max_length:
        return value

    return value[: max_length - len(suffix)] + suffix
