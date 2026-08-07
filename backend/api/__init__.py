"""
backend/api
-----------
API layer for the AI Health Screening System.

Current milestone: M2 — Domain Foundation.
REST endpoints are not implemented yet (BT-103).

Only the health check blueprint exists at this stage.
Additional blueprints will be registered in BT-103.
"""

from backend.api.health import health_bp

__all__ = ["health_bp"]
