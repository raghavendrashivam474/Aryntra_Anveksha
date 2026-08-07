"""
test_utils.py

Unit tests for backend.utils
"""

from __future__ import annotations

import pytest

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

from backend.utils.parsers import (
    parse_bool,
    parse_float,
    parse_int,
    parse_list,
    parse_optional,
)

from backend.utils.converters import (
    bytes_to_human,
    to_camel_case,
    to_pascal_case,
    to_snake_case,
    truncate,
)

from backend.utils.helpers import (
    chunk,
    flatten,
    generate_id,
    safe_get,
)

# =============================================================================
# Validators
# =============================================================================


class TestIsNonEmptyString:

    def test_valid(self):
        assert is_non_empty_string("hello") is True

    def test_empty(self):
        assert is_non_empty_string("") is False

    def test_whitespace(self):
        assert is_non_empty_string("   ") is False

    def test_non_string(self):
        assert is_non_empty_string(123) is False

    def test_none(self):
        assert is_non_empty_string(None) is False


class TestIsWithinLength:

    def test_within_range(self):
        assert is_within_length("hello", 1, 10) is True

    def test_at_minimum(self):
        assert is_within_length("hi", 2, 10) is True

    def test_at_maximum(self):
        assert is_within_length("hello", 0, 5) is True

    def test_below_minimum(self):
        assert is_within_length("h", 2, 10) is False

    def test_above_maximum(self):
        assert is_within_length("toolong", 0, 3) is False


class TestIsValidEmail:

    def test_valid_email(self):
        assert is_valid_email("user@example.com") is True

    def test_subdomain(self):
        assert is_valid_email("user@mail.example.com") is True

    def test_missing_at_symbol(self):
        assert is_valid_email("notanemail") is False

    def test_missing_domain(self):
        assert is_valid_email("user@") is False

    def test_missing_tld(self):
        assert is_valid_email("user@domain") is False

    def test_empty_string(self):
        assert is_valid_email("") is False


class TestIsValidUrl:

    def test_http(self):
        assert is_valid_url("http://example.com") is True

    def test_https(self):
        assert is_valid_url("https://example.com/path") is True

    def test_missing_scheme(self):
        assert is_valid_url("example.com") is False

    def test_unsupported_scheme(self):
        assert is_valid_url("ftp://example.com") is False


class TestIsValidSemanticVersion:

    def test_valid(self):
        assert is_valid_semantic_version("1.2.3") is True

    def test_zero_version(self):
        assert is_valid_semantic_version("0.0.0") is True

    def test_missing_patch(self):
        assert is_valid_semantic_version("1.2") is False

    def test_prefixed_version(self):
        assert is_valid_semantic_version("v1.2.3") is False


class TestIsPositiveInteger:

    def test_positive(self):
        assert is_positive_integer(1) is True

    def test_zero(self):
        assert is_positive_integer(0) is False

    def test_negative(self):
        assert is_positive_integer(-1) is False

    def test_boolean(self):
        assert is_positive_integer(True) is False

    def test_float(self):
        assert is_positive_integer(1.0) is False


class TestIsNonNegativeInteger:

    def test_positive(self):
        assert is_non_negative_integer(5) is True

    def test_zero(self):
        assert is_non_negative_integer(0) is True

    def test_negative(self):
        assert is_non_negative_integer(-1) is False

    def test_float(self):
        assert is_non_negative_integer(5.5) is False

    def test_boolean(self):
        assert is_non_negative_integer(False) is False


class TestIsWithinRange:

    def test_within(self):
        assert is_within_range(5, 1, 10) is True

    def test_at_minimum(self):
        assert is_within_range(1, 1, 10) is True

    def test_at_maximum(self):
        assert is_within_range(10, 1, 10) is True

    def test_below_range(self):
        assert is_within_range(0, 1, 10) is False

    def test_above_range(self):
        assert is_within_range(11, 1, 10) is False


class TestIsNonEmptyCollection:

    def test_list(self):
        assert is_non_empty_collection([1]) is True

    def test_empty_list(self):
        assert is_non_empty_collection([]) is False

    def test_dictionary(self):
        assert is_non_empty_collection({"a": 1}) is True

    def test_set(self):
        assert is_non_empty_collection({1}) is True

    def test_string_is_not_collection(self):
        assert is_non_empty_collection("hello") is False


class TestContainsOnly:

    def test_all_allowed(self):
        assert contains_only(["a", "b"], {"a", "b", "c"}) is True

    def test_contains_invalid(self):
        assert contains_only(["a", "x"], {"a", "b"}) is False

    def test_empty_collection(self):
        assert contains_only([], {"a"}) is True


class TestMatchesPattern:

    def test_valid_match(self):
        assert matches_pattern("ABC123", r"^[A-Z]{3}[0-9]{3}$") is True

    def test_invalid_match(self):
        assert matches_pattern("abc123", r"^[A-Z]{3}[0-9]{3}$") is False

    def test_empty_string(self):
        assert matches_pattern("", r".+") is False

    def test_invalid_pattern(self):
        with pytest.raises(Exception):
            matches_pattern("hello", r"[")

# =============================================================================
# Parsers
# =============================================================================


class TestParseInt:

    def test_string_number(self):
        assert parse_int("42") == 42

    def test_integer_input(self):
        assert parse_int(10) == 10

    def test_invalid_string(self):
        assert parse_int("abc") == 0

    def test_float_string_returns_default(self):
        assert parse_int("3.7") == 0

    def test_custom_default(self):
        assert parse_int("bad", default=-1) == -1


class TestParseFloat:

    def test_valid_float(self):
        assert parse_float("3.14") == pytest.approx(3.14)

    def test_integer_input(self):
        assert parse_float(5) == pytest.approx(5.0)

    def test_invalid_string(self):
        assert parse_float("abc") == 0.0

    def test_custom_default(self):
        assert parse_float("bad", default=1.5) == pytest.approx(1.5)


class TestParseBool:

    def test_true_string(self):
        assert parse_bool("true") is True

    def test_yes_string(self):
        assert parse_bool("yes") is True

    def test_one_string(self):
        assert parse_bool("1") is True

    def test_false_string(self):
        assert parse_bool("false") is False

    def test_no_string(self):
        assert parse_bool("no") is False

    def test_zero_string(self):
        assert parse_bool("0") is False

    def test_boolean_true(self):
        assert parse_bool(True) is True

    def test_boolean_false(self):
        assert parse_bool(False) is False

    def test_custom_default(self):
        assert parse_bool("maybe", default=False) is False


class TestParseList:

    def test_comma_delimited(self):
        assert parse_list("a,b,c") == ["a", "b", "c"]

    def test_strip_whitespace(self):
        assert parse_list("a, b, c") == ["a", "b", "c"]

    def test_custom_delimiter(self):
        assert parse_list("x|y|z", delimiter="|") == ["x", "y", "z"]

    def test_skip_empty_values(self):
        assert parse_list("a,,b") == ["a", "b"]

    def test_empty_string(self):
        assert parse_list("") == []

    def test_non_string(self):
        assert parse_list(123) == []


class TestParseOptional:

    def test_returns_value(self):
        assert parse_optional("hello") == "hello"

    def test_none_returns_default(self):
        assert parse_optional(None, default="x") == "x"

    def test_empty_string_returns_default(self):
        assert parse_optional("", default="x") == "x"

    def test_whitespace_returns_default(self):
        assert parse_optional("   ", default="x") == "x"

# =============================================================================
# Converters
# =============================================================================


class TestToSnakeCase:

    def test_pascal_case(self):
        assert to_snake_case("CamelCase") == "camel_case"

    def test_already_snake_case(self):
        assert to_snake_case("already_snake") == "already_snake"

    def test_uppercase_segment(self):
        assert to_snake_case("HTTPSRequest") == "https_request"

    def test_single_word(self):
        assert to_snake_case("Hello") == "hello"

    def test_empty_string(self):
        assert to_snake_case("") == ""


class TestToCamelCase:

    def test_snake_case(self):
        assert to_camel_case("snake_case") == "snakeCase"

    def test_single_word(self):
        assert to_camel_case("hello") == "hello"

    def test_multiple_words(self):
        assert to_camel_case("hello_world_foo") == "helloWorldFoo"

    def test_empty_string(self):
        assert to_camel_case("") == ""


class TestToPascalCase:

    def test_snake_case(self):
        assert to_pascal_case("snake_case") == "SnakeCase"

    def test_single_word(self):
        assert to_pascal_case("hello") == "Hello"

    def test_multiple_words(self):
        assert to_pascal_case("hello_world_test") == "HelloWorldTest"

    def test_empty_string(self):
        assert to_pascal_case("") == ""


class TestBytesToHuman:

    def test_bytes(self):
        assert bytes_to_human(512) == "512.0 B"

    def test_kilobytes(self):
        assert bytes_to_human(1024) == "1.0 KB"

    def test_megabytes(self):
        assert bytes_to_human(1024 * 1024) == "1.0 MB"

    def test_gigabytes(self):
        assert bytes_to_human(1024 * 1024 * 1024) == "1.0 GB"

    def test_zero_bytes(self):
        assert bytes_to_human(0) == "0.0 B"


class TestTruncate:

    def test_short_string_unchanged(self):
        assert truncate("Hi", 10) == "Hi"

    def test_truncated(self):
        assert truncate("Hello, world!", 8) == "Hello..."

    def test_exact_length(self):
        assert truncate("Hello", 5) == "Hello"

    def test_custom_suffix(self):
        assert truncate("Hello world", 7, suffix="--") == "Hello--"

    def test_empty_string(self):
        assert truncate("", 5) == ""

# =============================================================================
# Helpers
# =============================================================================


class TestGenerateId:

    def test_returns_string(self):
        assert isinstance(generate_id(), str)

    def test_non_empty(self):
        assert len(generate_id()) > 0

    def test_prefix(self):
        assert generate_id("req").startswith("req_")

    def test_unique(self):
        assert generate_id() != generate_id()


class TestChunk:

    def test_even_split(self):
        assert chunk([1, 2, 3, 4], 2) == [
            [1, 2],
            [3, 4],
        ]

    def test_uneven_split(self):
        assert chunk([1, 2, 3, 4, 5], 2) == [
            [1, 2],
            [3, 4],
            [5],
        ]

    def test_size_larger_than_collection(self):
        assert chunk([1, 2], 10) == [[1, 2]]

    def test_empty_collection(self):
        assert chunk([], 3) == []

    def test_invalid_chunk_size(self):
        with pytest.raises(ValueError):
            chunk([1, 2, 3], 0)


class TestFlatten:

    def test_basic(self):
        assert flatten([[1, 2], [3, 4]]) == [
            1,
            2,
            3,
            4,
        ]

    def test_single_list(self):
        assert flatten([[1, 2, 3]]) == [
            1,
            2,
            3,
        ]

    def test_empty(self):
        assert flatten([]) == []

    def test_mixed_lengths(self):
        assert flatten([[1], [2, 3], [4, 5, 6]]) == [
            1,
            2,
            3,
            4,
            5,
            6,
        ]


class TestSafeGet:

    def test_nested_value(self):
        data = {
            "a": {
                "b": {
                    "c": 42,
                }
            }
        }

        assert safe_get(data, "a", "b", "c") == 42

    def test_missing_key_returns_default(self):
        data = {
            "a": 1,
        }

        assert safe_get(data, "b", default=0) == 0

    def test_partial_path_returns_default(self):
        data = {
            "a": {
                "b": 1,
            }
        }

        assert safe_get(data, "a", "c", default="x") == "x"

    def test_empty_dictionary(self):
        assert safe_get({}, "a", default=None) is None

    def test_non_dictionary_intermediate(self):
        data = {
            "a": "string",
        }

        assert safe_get(data, "a", "b", default=0) == 0


# =============================================================================
# End of File
# =============================================================================