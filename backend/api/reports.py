"""
BT-106 | Reports REST API
FastAPI router - read-only endpoints.

GET /reports/{screening_id}          - full JSON report
GET /reports/{screening_id}/pdf      - PDF download
GET /reports/{screening_id}/csv      - CSV download
GET /reports/{screening_id}/summary  - lightweight preview
"""

from __future__ import annotations

import dataclasses
import io
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response, StreamingResponse

from reports.report_service import ReportService, ReportNotFoundError


router = APIRouter(prefix="/reports", tags=["Reports"])


# ---------------------------------------------------------------------------
# Dependency injection shim
# ---------------------------------------------------------------------------

def _get_report_service() -> ReportService:           # pragma: no cover
    """
    Wire up repositories from the application container.
    Override in tests via app.dependency_overrides[_get_report_service].
    """
    from repositories.screening_repository import ScreeningRepository
    from repositories.patient_repository import PatientRepository
    from repositories.assessment_repository import AssessmentRepository
    from repositories.recommendation_repository import RecommendationRepository
    from repositories.response_repository import ResponseRepository

    try:
        from repositories.ai_repository import AIRepository
        ai_repo = AIRepository()
    except ImportError:
        ai_repo = None

    return ReportService(
        screening_repository=ScreeningRepository(),
        patient_repository=PatientRepository(),
        assessment_repository=AssessmentRepository(),
        recommendation_repository=RecommendationRepository(),
        response_repository=ResponseRepository(),
        ai_repository=ai_repo,
    )


# ---------------------------------------------------------------------------
# Serialisation helper
# ---------------------------------------------------------------------------

def _serial(obj):
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return {k: _serial(v) for k, v in dataclasses.asdict(obj).items()}
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, (list, tuple)):
        return [_serial(i) for i in obj]
    return obj


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/{screening_id}", summary="Full JSON Report")
def get_report(
    screening_id: str,
    template: str = Query(default="health_screening"),
    service: ReportService = Depends(_get_report_service),
):
    try:
        report = service.get_report(screening_id, template_name=template)
    except ReportNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {exc}")
    return _serial(report)


@router.get("/{screening_id}/pdf", summary="Download PDF Report")
def get_pdf(
    screening_id: str,
    template: str = Query(default="health_screening"),
    service: ReportService = Depends(_get_report_service),
):
    try:
        pdf_bytes = service.export_pdf(screening_id, template_name=template)
    except ReportNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {exc}")

    filename = f"health_report_{screening_id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{screening_id}/csv", summary="Download CSV Report")
def get_csv(
    screening_id: str,
    service: ReportService = Depends(_get_report_service),
):
    try:
        csv_content = service.export_csv(screening_id)
    except ReportNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"CSV generation failed: {exc}")

    filename = f"health_report_{screening_id}.csv"
    return StreamingResponse(
        io.StringIO(csv_content),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{screening_id}/summary", summary="Report Summary Preview")
def get_summary(
    screening_id: str,
    service: ReportService = Depends(_get_report_service),
):
    try:
        return service.get_summary(screening_id)
    except ReportNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Summary generation failed: {exc}")