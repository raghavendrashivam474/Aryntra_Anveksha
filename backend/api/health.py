"""
backend/api/health.py
----------------------
Health check endpoint stub.

Returns application status. Database connectivity check is deferred
to BT-103 once the database layer is properly configured.

Endpoint:
    GET /api/health  (registration handled by BT-103)
"""

from __future__ import annotations


def health_check() -> dict:
    """
    Return a basic health status payload.

    Returns:
        Dictionary with status and milestone information.
    """
    return {
        "status": "ok",
        "milestone": "M2 — Domain Foundation",
        "domain": "loaded",
    }
