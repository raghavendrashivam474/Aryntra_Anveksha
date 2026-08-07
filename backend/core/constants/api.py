"""
api.py
------
API-related constants for the Aryntra framework.
"""

from __future__ import annotations


class HttpMethod:
    """Standard HTTP method string constants."""

    GET: str = "GET"
    POST: str = "POST"
    PUT: str = "PUT"
    PATCH: str = "PATCH"
    DELETE: str = "DELETE"
    HEAD: str = "HEAD"
    OPTIONS: str = "OPTIONS"

    ALL: tuple[str, ...] = (GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS)


class HttpStatus:
    """Common HTTP status code integer constants."""

    # 2xx Success
    OK: int = 200
    CREATED: int = 201
    ACCEPTED: int = 202
    NO_CONTENT: int = 204

    # 3xx Redirection
    MOVED_PERMANENTLY: int = 301
    FOUND: int = 302
    NOT_MODIFIED: int = 304

    # 4xx Client Errors
    BAD_REQUEST: int = 400
    UNAUTHORIZED: int = 401
    FORBIDDEN: int = 403
    NOT_FOUND: int = 404
    METHOD_NOT_ALLOWED: int = 405
    CONFLICT: int = 409
    UNPROCESSABLE_ENTITY: int = 422
    TOO_MANY_REQUESTS: int = 429

    # 5xx Server Errors
    INTERNAL_SERVER_ERROR: int = 500
    BAD_GATEWAY: int = 502
    SERVICE_UNAVAILABLE: int = 503
    GATEWAY_TIMEOUT: int = 504


class ContentType:
    """Common HTTP Content-Type header values."""

    JSON: str = "application/json"
    FORM: str = "application/x-www-form-urlencoded"
    MULTIPART: str = "multipart/form-data"
    TEXT: str = "text/plain"
    HTML: str = "text/html"
    XML: str = "application/xml"
