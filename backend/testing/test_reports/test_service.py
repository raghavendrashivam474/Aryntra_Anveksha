"""BT-106 | Service Tests"""

from __future__ import annotations

import pytest
from unittest.mock import MagicMock

from reports.report_service import ReportNotFoundError, ReportService
from reports.dto import HealthReport


def _svc(mock_repos):
    return ReportService(
        screening_repository=mock_repos["screening"],
        patient_repository=mock_repos["patient"],
        assessment_repository=mock_repos["assessment"],
        recommendation_repository=mock_repos["recommendation"],
        response_repository=mock_repos["response"],
        ai_repository=mock_repos["ai"],
    )


class TestGetReport:
    def test_returns_health_report(self, mock_repos):
        assert isinstance(_svc(mock_repos).get_report("SCR-001"), HealthReport)

    def test_patient_name(self, mock_repos):
        assert _svc(mock_repos).get_report("SCR-001").patient.full_name == "Aisha Patel"

    def test_risk_level(self, mock_repos):
        assert _svc(mock_repos).get_report("SCR-001").assessment.risk_level == "MODERATE"

    def test_recommendation_count(self, mock_repos):
        assert _svc(mock_repos).get_report("SCR-001").recommendations.total_count == 3

    def test_response_count(self, mock_repos):
        assert _svc(mock_repos).get_report("SCR-001").screening.total_responses == 5

    def test_missing_screening_raises(self, mock_repos):
        mock_repos["screening"].get_by_id.return_value = None
        with pytest.raises(ReportNotFoundError):
            _svc(mock_repos).get_report("MISSING")

    def test_missing_patient_raises(self, mock_repos):
        mock_repos["patient"].get_by_id.return_value = None
        with pytest.raises(ReportNotFoundError):
            _svc(mock_repos).get_report("SCR-001")

    def test_missing_assessment_raises(self, mock_repos):
        mock_repos["assessment"].get_by_screening_id.return_value = None
        with pytest.raises(ReportNotFoundError):
            _svc(mock_repos).get_report("SCR-001")

    def test_ai_none_without_ai_repo(self, mock_repos):
        svc = ReportService(
            screening_repository=mock_repos["screening"],
            patient_repository=mock_repos["patient"],
            assessment_repository=mock_repos["assessment"],
            recommendation_repository=mock_repos["recommendation"],
            response_repository=mock_repos["response"],
            ai_repository=None,
        )
        assert svc.get_report("SCR-001").ai_insights is None

    def test_empty_recs_handled(self, mock_repos):
        mock_repos["recommendation"].get_by_screening_id.return_value = []
        assert _svc(mock_repos).get_report("SCR-001").recommendations.total_count == 0

    def test_template_applied(self, mock_repos):
        r = _svc(mock_repos).get_report("SCR-001", template_name="hospital")
        assert r.header.template_name == "hospital"


class TestExports:
    def test_json_is_string(self, mock_repos):
        assert isinstance(_svc(mock_repos).export_json("SCR-001"), str)

    def test_csv_is_string(self, mock_repos):
        assert isinstance(_svc(mock_repos).export_csv("SCR-001"), str)

    def test_pdf_is_bytes(self, mock_repos):
        assert isinstance(_svc(mock_repos).export_pdf("SCR-001"), bytes)

    def test_summary_risk_level(self, mock_repos):
        assert _svc(mock_repos).get_summary("SCR-001")["risk_level"] == "MODERATE"

    def test_summary_screening_id(self, mock_repos):
        assert _svc(mock_repos).get_summary("SCR-001")["screening_id"] == "SCR-001"

    def test_summary_rec_count(self, mock_repos):
        assert _svc(mock_repos).get_summary("SCR-001")["recommendation_count"] == 3


class TestReadOnlyGuarantee:
    def test_no_create_called(self, mock_repos):
        _svc(mock_repos).get_report("SCR-001")
        for repo in mock_repos.values():
            assert not repo.create.called if hasattr(repo, "create") else True

    def test_no_update_called(self, mock_repos):
        _svc(mock_repos).get_report("SCR-001")
        for repo in mock_repos.values():
            assert not repo.update.called if hasattr(repo, "update") else True

    def test_no_delete_called(self, mock_repos):
        _svc(mock_repos).get_report("SCR-001")
        for repo in mock_repos.values():
            assert not repo.delete.called if hasattr(repo, "delete") else True