"""
backend.utils
-------------
Public utility API for the Aryntra framework.

Usage:
    from backend.utils import is_valid_email, parse_bool
    from backend.utils import to_snake_case, generate_id
"""

from __future__ import annotations

from backend.utils.converters import (
    bytes_to_human,
    to_camel_case,
    to_pascal_case,
    to_snake_case,
    truncate,
)
from backend.utils.helpers import chunk, flatten, generate_id, retry, safe_get
from backend.utils.parsers import parse_bool, parse_float, parse_int, parse_list, parse_optional
from backend.utils.validators import (
    contains_only,
    is_non_empty_collection,
    is_non_empty_string,
    is_non_negative_integer,
    is_positive_integer,
    is_valid_email,
    is_valid_semantic_version,
    is_valid_url,
    is_within_length,
    is_within_range,
    matches_pattern,
)

__all__ = [
    # Validators
    "is_non_empty_string",
    "is_within_length",
    "matches_pattern",
    "is_valid_email",
    "is_valid_url",
    "is_valid_semantic_version",
    "is_positive_integer",
    "is_non_negative_integer",
    "is_within_range",
    "is_non_empty_collection",
    "contains_only",
    # Parsers
    "parse_int",
    "parse_float",
    "parse_bool",
    "parse_list",
    "parse_optional",
    # Converters
    "to_snake_case",
    "to_camel_case",
    "to_pascal_case",
    "bytes_to_human",
    "truncate",
    # Helpers
    "generate_id",
    "retry",
    "chunk",
    "flatten",
    "safe_get",
]
