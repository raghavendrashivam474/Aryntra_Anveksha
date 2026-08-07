"""
test_constants.py

Unit tests for backend.core.constants
"""

from __future__ import annotations

from backend.core.constants import (
    ContentType,
    EnvironmentName,
    HttpMethod,
    HttpStatus,
    LogLevel,
    PaginationDefaults,
    RetryDefaults,
    TimeoutDefaults,
)


class TestHttpMethod:

    def test_get(self):
        assert HttpMethod.GET == "GET"

    def test_post(self):
        assert HttpMethod.POST == "POST"

    def test_put(self):
        assert HttpMethod.PUT == "PUT"

    def test_patch(self):
        assert HttpMethod.PATCH == "PATCH"

    def test_delete(self):
        assert HttpMethod.DELETE == "DELETE"

    def test_all_is_tuple(self):
        assert isinstance(HttpMethod.ALL, tuple)

    def test_all_contains_standard_methods(self):
        for method in ("GET", "POST", "PUT", "PATCH", "DELETE"):
            assert method in HttpMethod.ALL


class TestHttpStatus:

    def test_ok(self):
        assert HttpStatus.OK == 200

    def test_created(self):
        assert HttpStatus.CREATED == 201

    def test_no_content(self):
        assert HttpStatus.NO_CONTENT == 204

    def test_bad_request(self):
        assert HttpStatus.BAD_REQUEST == 400

    def test_unauthorized(self):
        assert HttpStatus.UNAUTHORIZED == 401

    def test_not_found(self):
        assert HttpStatus.NOT_FOUND == 404

    def test_conflict(self):
        assert HttpStatus.CONFLICT == 409

    def test_internal_server_error(self):
        assert HttpStatus.INTERNAL_SERVER_ERROR == 500

    def test_service_unavailable(self):
        assert HttpStatus.SERVICE_UNAVAILABLE == 503

    def test_all_are_integers(self):
        codes = [
            HttpStatus.OK,
            HttpStatus.CREATED,
            HttpStatus.NOT_FOUND,
            HttpStatus.INTERNAL_SERVER_ERROR,
        ]

        for code in codes:
            assert isinstance(code, int)


class TestContentType:

    def test_json(self):
        assert ContentType.JSON == "application/json"

    def test_text(self):
        assert ContentType.TEXT == "text/plain"


class TestEnvironmentName:

    def test_development(self):
        assert EnvironmentName.DEVELOPMENT == "development"

    def test_testing(self):
        assert EnvironmentName.TESTING == "testing"

    def test_production(self):
        assert EnvironmentName.PRODUCTION == "production"

    def test_all_is_tuple(self):
        assert isinstance(EnvironmentName.ALL, tuple)

    def test_all_contains_three_environments(self):
        assert len(EnvironmentName.ALL) == 3


class TestLogLevel:

    def test_debug(self):
        assert LogLevel.DEBUG == "DEBUG"

    def test_info(self):
        assert LogLevel.INFO == "INFO"

    def test_warning(self):
        assert LogLevel.WARNING == "WARNING"

    def test_error(self):
        assert LogLevel.ERROR == "ERROR"

    def test_critical(self):
        assert LogLevel.CRITICAL == "CRITICAL"

    def test_all_contains_five_levels(self):
        assert len(LogLevel.ALL) == 5


class TestPaginationDefaults:

    def test_page(self):
        assert PaginationDefaults.PAGE == 1

    def test_page_size(self):
        assert PaginationDefaults.PAGE_SIZE == 20

    def test_max_page_size(self):
        assert PaginationDefaults.MAX_PAGE_SIZE == 100

    def test_page_size_less_than_max(self):
        assert PaginationDefaults.PAGE_SIZE <= PaginationDefaults.MAX_PAGE_SIZE


class TestTimeoutDefaults:

    def test_connection(self):
        assert TimeoutDefaults.CONNECTION == 5

    def test_read(self):
        assert TimeoutDefaults.READ == 30

    def test_write(self):
        assert TimeoutDefaults.WRITE == 30

    def test_all_positive(self):
        for value in (
            TimeoutDefaults.CONNECTION,
            TimeoutDefaults.READ,
            TimeoutDefaults.WRITE,
        ):
            assert value > 0


class TestRetryDefaults:

    def test_max_attempts(self):
        assert RetryDefaults.MAX_ATTEMPTS == 3

    def test_backoff_factor(self):
        assert RetryDefaults.BACKOFF_FACTOR > 0

    def test_max_backoff(self):
        assert RetryDefaults.MAX_BACKOFF > 0