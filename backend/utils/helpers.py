"""
helpers.py
----------
Generic utility helpers for the Aryntra framework.

These helpers solve common programming tasks that do not belong
to any specific domain or module category.

No business logic belongs here.
"""

from __future__ import annotations

import time
import uuid
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def generate_id(prefix: str = "") -> str:
    """
    Generate a unique identifier string.

    Args:
        prefix: Optional prefix separated by underscore.

    Returns:
        Unique ID string.

    Examples:
        generate_id()           -> "a1b2c3d4e5f6..."
        generate_id("req")      -> "req_a1b2c3d4e5f6..."
    """
    uid = uuid.uuid4().hex

    if prefix:
        return f"{prefix}_{uid}"

    return uid


def retry(
    func: Callable[[], T],
    attempts: int = 3,
    delay: float = 0.5,
    exceptions: tuple = (Exception,),
) -> T:
    """
    Retry a callable on failure up to a maximum number of attempts.

    Args:
        func:       Callable to execute.
        attempts:   Maximum number of attempts. Default 3.
        delay:      Seconds to wait between attempts. Default 0.5.
        exceptions: Exception types that trigger a retry.

    Returns:
        Return value of func on success.

    Raises:
        The last exception raised after all attempts are exhausted.

    Example:
        result = retry(lambda: fetch_data(), attempts=3, delay=1.0)
    """
    last_exception: Exception | None = None

    for attempt in range(1, attempts + 1):
        try:
            return func()
        except exceptions as exc:
            last_exception = exc
            if attempt < attempts:
                time.sleep(delay)

    raise last_exception


def chunk(items: list[T], size: int) -> list[list[T]]:
    """
    Split a list into chunks of a given size.

    Args:
        items: List to split.
        size:  Maximum size of each chunk.

    Returns:
        List of lists.

    Example:
        chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    """
    if size <= 0:
        raise ValueError(f"Chunk size must be positive. Received: {size}")

    return [items[i : i + size] for i in range(0, len(items), size)]


def flatten(nested: list[list[T]]) -> list[T]:
    """
    Flatten a list of lists into a single list.

    Args:
        nested: List of lists.

    Returns:
        Flat list.

    Example:
        flatten([[1, 2], [3, 4], [5]]) == [1, 2, 3, 4, 5]
    """
    return [item for sublist in nested for item in sublist]


def safe_get(data: dict, *keys: str, default: object = None) -> object:
    """
    Safely retrieve a nested value from a dictionary.

    Args:
        data:    Source dictionary.
        keys:    Sequence of keys forming the path.
        default: Value returned if any key is absent.

    Returns:
        Nested value or default.

    Example:
        safe_get({"a": {"b": {"c": 42}}}, "a", "b", "c") == 42
        safe_get({"a": 1}, "a", "b", default=0) == 0
    """
    current = data

    for key in keys:
        if not isinstance(current, dict):
            return default
        current = current.get(key, default)

        if current is default:
            return default

    return current
