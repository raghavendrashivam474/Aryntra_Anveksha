"""BT-106 | API Tests"""

from __future__ import annotations

import pytest
from unittest.mock import MagicMock
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.reports import router, _get_report_service
from reports.report_service import ReportNotFoundError


@pytest.fixture
def app(mock_repos):
    from reports.report_service import ReportService
    service = ReportService(
        screening_repository=mock_repos["screening"],
        patient_repository=mock_repos["patient"],
        assessment_repository=mock_repos["assessment"],
        recommendation_repository=mock_repos["recommendation"],
        response_repository=mock_repos["response"],
        ai_repository=mock_repos["ai"],
    )
    _app = FastAPI()
    _app.include_router(router)
    _app.dependency_overrides[_get_report_service] = lambda: service
    return _app


@pytest.fixture
def client(app):
    return TestClient(app)


@pytest.fixture
def missing_client(mock_repos):
    svc = MagicMock()
    svc.get_report.side_effect  = ReportNotFoundError("not found")
    svc.export_json.side_effect = ReportNotFoundError("not found")
    svc.export_csv.side_effect  = ReportNotFoundError("not found")
    svc.export_pdf.side_effect  = ReportNotFoundError("not found")
    svc.get_summary.side_effect = ReportNotFoundError("not found")
    _app = FastAPI()
    _app.include_router(router)
    _app.dependency_overrides[_get_report_service] = lambda: svc
    return TestClient(_app)


class TestGetReport:
    def test_200(self, client):
        assert client.get("/reports/SCR-001").status_code == 200

    def test_is_json(self, client):
        assert "application/json" in client.get("/reports/SCR-001").headers["content-type"]

    def test_patient_name(self, client):
        assert "Aisha Patel" in client.get("/reports/SCR-001").text

    def test_risk_level(self, client):
        assert client.get("/reports/SCR-001").json()["assessment"]["risk_level"] == "MODERATE"

    def test_404(self, missing_client):
        assert missing_client.get("/reports/MISSING").status_code == 404

    def test_template_param(self, client):
        assert client.get("/reports/SCR-001?template=hospital").status_code == 200

    def test_full_report_has_nested_sections(self, client):
        """Full report is a nested structure with section objects."""
        data = client.get("/reports/SCR-001").json()
        assert "header" in data
        assert "patient" in data
        assert "screening" in data
        assert "assessment" in data
        assert "recommendations" in data


class TestGetPDF:
    def test_200(self, client):
        assert client.get("/reports/SCR-001/pdf").status_code == 200

    def test_content_type(self, client):
        assert "application/pdf" in client.get("/reports/SCR-001/pdf").headers["content-type"]

    def test_attachment(self, client):
        assert "attachment" in client.get("/reports/SCR-001/pdf").headers["content-disposition"]

    def test_filename(self, client):
        assert "SCR-001" in client.get("/reports/SCR-001/pdf").headers["content-disposition"]

    def test_has_content(self, client):
        assert len(client.get("/reports/SCR-001/pdf").content) > 0

    def test_404(self, missing_client):
        assert missing_client.get("/reports/MISSING/pdf").status_code == 404


class TestGetCSV:
    def test_200(self, client):
        assert client.get("/reports/SCR-001/csv").status_code == 200

    def test_content_type(self, client):
        assert "text/csv" in client.get("/reports/SCR-001/csv").headers["content-type"]

    def test_filename(self, client):
        assert "SCR-001" in client.get("/reports/SCR-001/csv").headers["content-disposition"]

    def test_patient_name(self, client):
        assert "Aisha Patel" in client.get("/reports/SCR-001/csv").text

    def test_404(self, missing_client):
        assert missing_client.get("/reports/MISSING/csv").status_code == 404


class TestGetSummary:
    def test_200(self, client):
        assert client.get("/reports/SCR-001/summary").status_code == 200

    def test_risk_level(self, client):
        assert client.get("/reports/SCR-001/summary").json()["risk_level"] == "MODERATE"

    def test_patient_name(self, client):
        assert client.get("/reports/SCR-001/summary").json()["patient_name"] == "Aisha Patel"

    def test_rec_count(self, client):
        assert client.get("/reports/SCR-001/summary").json()["recommendation_count"] == 3

    def test_summary_is_flat_not_nested(self, client):
        """
        Summary must be a flat dict of scalar fields.
        It must NOT contain nested section objects (header, screening, etc).
        Full report is nested - summary is deliberately flattened for previews.
        """
        summary = client.get("/reports/SCR-001/summary").json()

        # Must contain flat preview fields
        assert "risk_level" in summary
        assert "patient_name" in summary
        assert "recommendation_count" in summary
        assert "screening_id" in summary

        # Must NOT contain nested section keys
        assert "header" not in summary
        assert "screening" not in summary
        assert "assessment" not in summary
        assert "recommendations" not in summary
        assert "disclaimer" not in summary

    def test_summary_values_are_scalars(self, client):
        """Every value in the summary must be a scalar - no nested dicts."""
        summary = client.get("/reports/SCR-001/summary").json()
        for key, value in summary.items():
            assert not isinstance(value, dict), (
                f"Summary key '{key}' is a nested dict - summary must be flat"
            )

    def test_404(self, missing_client):
        assert missing_client.get("/reports/MISSING/summary").status_code == 404