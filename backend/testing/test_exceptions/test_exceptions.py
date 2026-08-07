"""
test_exceptions.py
------------------
Unit tests for backend.core.exceptions
"""

from __future__ import annotations

import pytest

from backend.core.exceptions import (
    AryntraError,
    ConfigurationError,
    InvalidConfigurationError,
    InvalidValueError,
    MissingConfigurationError,
    MissingFieldError,
    ResourceConflictError,
    ResourceError,
    ResourceNotFoundError,
    ResourceUnavailableError,
    ValidationError,
)


# ---------------------------------------------------------------------------
# AryntraError — base
# ---------------------------------------------------------------------------

class TestAryntraError:

    def test_basic_construction(self):
        exc = AryntraError(message="Something went wrong.")
        assert exc.message == "Something went wrong."
        assert exc.code is None
        assert exc.detail == {}

    def test_with_code(self):
        exc = AryntraError(message="Error.", code="ERR_001")
        assert exc.code == "ERR_001"

    def test_with_detail(self):
        exc = AryntraError(message="Error.", detail={"key": "value"})
        assert exc.detail == {"key": "value"}

    def test_str_without_code(self):
        exc = AryntraError(message="Error occurred.")
        assert str(exc) == "Error occurred."

    def test_str_with_code(self):
        exc = AryntraError(message="Error occurred.", code="ERR_001")
        assert "[ERR_001]" in str(exc)
        assert "Error occurred." in str(exc)

    def test_repr(self):
        exc = AryntraError(message="Error.", code="ERR")
        assert "AryntraError" in repr(exc)

    def test_to_dict(self):
        exc = AryntraError(message="Error.", code="ERR", detail={"x": 1})
        d = exc.to_dict()
        assert d["error"] == "AryntraError"
        assert d["message"] == "Error."
        assert d["code"] == "ERR"
        assert d["detail"] == {"x": 1}

    def test_is_exception(self):
        exc = AryntraError(message="Error.")
        assert isinstance(exc, Exception)

    def test_can_be_raised_and_caught(self):
        with pytest.raises(AryntraError):
            raise AryntraError(message="Raised.")


# ---------------------------------------------------------------------------
# ValidationError
# ---------------------------------------------------------------------------

class TestValidationError:

    def test_basic_construction(self):
        exc = ValidationError(message="Invalid input.")
        assert exc.message == "Invalid input."
        assert exc.field is None

    def test_with_field(self):
        exc = ValidationError(message="Invalid.", field="email")
        assert exc.field == "email"

    def test_to_dict_includes_field(self):
        exc = ValidationError(message="Invalid.", field="email")
        assert exc.to_dict()["field"] == "email"

    def test_is_aryntra_error(self):
        assert isinstance(ValidationError(message="x"), AryntraError)


class TestMissingFieldError:

    def test_default_message(self):
        exc = MissingFieldError(field="username")
        assert "username" in exc.message
        assert exc.field == "username"

    def test_code_is_missing_field(self):
        exc = MissingFieldError(field="email")
        assert exc.code == "MISSING_FIELD"

    def test_custom_message(self):
        exc = MissingFieldError(field="email", message="Email is required.")
        assert exc.message == "Email is required."

    def test_is_validation_error(self):
        assert isinstance(MissingFieldError(field="x"), ValidationError)

    def test_is_aryntra_error(self):
        assert isinstance(MissingFieldError(field="x"), AryntraError)


class TestInvalidValueError:

    def test_default_message(self):
        exc = InvalidValueError(field="age", value=-1)
        assert "age" in exc.message
        assert exc.field == "age"

    def test_code_is_invalid_value(self):
        exc = InvalidValueError(field="age", value=-1)
        assert exc.code == "INVALID_VALUE"

    def test_custom_reason(self):
        exc = InvalidValueError(field="age", value=-1, reason="Must be positive.")
        assert exc.message == "Must be positive."

    def test_value_stored(self):
        exc = InvalidValueError(field="age", value=-1)
        assert exc.value == -1

    def test_is_validation_error(self):
        assert isinstance(InvalidValueError(field="x"), ValidationError)


# ---------------------------------------------------------------------------
# ConfigurationError
# ---------------------------------------------------------------------------

class TestConfigurationError:

    def test_basic_construction(self):
        exc = ConfigurationError(message="Bad config.")
        assert exc.message == "Bad config."
        assert exc.key is None

    def test_with_key(self):
        exc = ConfigurationError(message="Bad config.", key="SECRET_KEY")
        assert exc.key == "SECRET_KEY"

    def test_to_dict_includes_key(self):
        exc = ConfigurationError(message="Bad config.", key="APP_ENV")
        assert exc.to_dict()["key"] == "APP_ENV"

    def test_is_aryntra_error(self):
        assert isinstance(ConfigurationError(message="x"), AryntraError)


class TestMissingConfigurationError:

    def test_default_message(self):
        exc = MissingConfigurationError(key="SECRET_KEY")
        assert "SECRET_KEY" in exc.message

    def test_code_is_missing_configuration(self):
        exc = MissingConfigurationError(key="SECRET_KEY")
        assert exc.code == "MISSING_CONFIGURATION"

    def test_key_stored(self):
        exc = MissingConfigurationError(key="APP_ENV")
        assert exc.key == "APP_ENV"

    def test_is_configuration_error(self):
        assert isinstance(MissingConfigurationError(key="x"), ConfigurationError)


class TestInvalidConfigurationError:

    def test_default_message(self):
        exc = InvalidConfigurationError(key="APP_ENV", value="staging")
        assert "APP_ENV" in exc.message
        assert "staging" in exc.message

    def test_code_is_invalid_configuration(self):
        exc = InvalidConfigurationError(key="APP_ENV", value="staging")
        assert exc.code == "INVALID_CONFIGURATION"

    def test_custom_reason(self):
        exc = InvalidConfigurationError(
            key="APP_ENV",
            value="staging",
            reason="Only development, testing, production are valid.",
        )
        assert "Only development" in exc.message

    def test_value_stored(self):
        exc = InvalidConfigurationError(key="APP_ENV", value="staging")
        assert exc.value == "staging"


# ---------------------------------------------------------------------------
# ResourceError
# ---------------------------------------------------------------------------

class TestResourceError:

    def test_basic_construction(self):
        exc = ResourceError(message="Resource error.")
        assert exc.message == "Resource error."
        assert exc.resource_type is None
        assert exc.resource_id is None

    def test_with_resource_info(self):
        exc = ResourceError(
            message="Error.",
            resource_type="user",
            resource_id="usr_001",
        )
        assert exc.resource_type == "user"
        assert exc.resource_id == "usr_001"

    def test_to_dict_includes_resource_fields(self):
        exc = ResourceError(
            message="Error.",
            resource_type="document",
            resource_id="doc_001",
        )
        d = exc.to_dict()
        assert d["resource_type"] == "document"
        assert d["resource_id"] == "doc_001"

    def test_is_aryntra_error(self):
        assert isinstance(ResourceError(message="x"), AryntraError)


class TestResourceNotFoundError:

    def test_default_message_without_id(self):
        exc = ResourceNotFoundError(resource_type="user")
        assert "User" in exc.message

    def test_default_message_with_id(self):
        exc = ResourceNotFoundError(resource_type="user", resource_id="usr_123")
        assert "usr_123" in exc.message

    def test_code_is_resource_not_found(self):
        exc = ResourceNotFoundError(resource_type="user")
        assert exc.code == "RESOURCE_NOT_FOUND"

    def test_is_resource_error(self):
        assert isinstance(ResourceNotFoundError(resource_type="x"), ResourceError)

    def test_is_aryntra_error(self):
        assert isinstance(ResourceNotFoundError(resource_type="x"), AryntraError)


class TestResourceUnavailableError:

    def test_default_message(self):
        exc = ResourceUnavailableError(resource_type="database")
        assert "Database" in exc.message

    def test_code_is_resource_unavailable(self):
        exc = ResourceUnavailableError(resource_type="database")
        assert exc.code == "RESOURCE_UNAVAILABLE"

    def test_is_resource_error(self):
        assert isinstance(ResourceUnavailableError(resource_type="x"), ResourceError)


class TestResourceConflictError:

    def test_default_message(self):
        exc = ResourceConflictError(resource_type="user", resource_id="usr_001")
        assert "usr_001" in exc.message

    def test_custom_reason(self):
        exc = ResourceConflictError(
            resource_type="user",
            reason="Email already registered.",
        )
        assert "Email already registered." in exc.message

    def test_code_is_resource_conflict(self):
        exc = ResourceConflictError(resource_type="user")
        assert exc.code == "RESOURCE_CONFLICT"

    def test_is_resource_error(self):
        assert isinstance(ResourceConflictError(resource_type="x"), ResourceError)


# ---------------------------------------------------------------------------
# Hierarchy — catch by parent class
# ---------------------------------------------------------------------------

class TestExceptionHierarchy:

    def test_catch_all_as_aryntra_error(self):
        exceptions = [
            MissingFieldError(field="x"),
            InvalidValueError(field="x"),
            MissingConfigurationError(key="x"),
            InvalidConfigurationError(key="x", value="y"),
            ResourceNotFoundError(resource_type="x"),
            ResourceUnavailableError(resource_type="x"),
            ResourceConflictError(resource_type="x"),
        ]
        for exc in exceptions:
            assert isinstance(exc, AryntraError), f"{type(exc)} is not AryntraError"

    def test_catch_validation_subclasses_as_validation_error(self):
        for exc in [MissingFieldError(field="x"), InvalidValueError(field="x")]:
            assert isinstance(exc, ValidationError)

    def test_catch_configuration_subclasses_as_configuration_error(self):
        for exc in [
            MissingConfigurationError(key="x"),
            InvalidConfigurationError(key="x", value="y"),
        ]:
            assert isinstance(exc, ConfigurationError)

    def test_catch_resource_subclasses_as_resource_error(self):
        for exc in [
            ResourceNotFoundError(resource_type="x"),
            ResourceUnavailableError(resource_type="x"),
            ResourceConflictError(resource_type="x"),
        ]:
            assert isinstance(exc, ResourceError)
