"""BT-106 | Exporter Tests"""

from __future__ import annotations

import json
import pytest

from reports.exporters import CSVExporter, JSONExporter, PDFExporter


class TestJSONExporter:
    def test_valid_json(self, built_report):
        assert isinstance(json.loads(JSONExporter().export(built_report)), dict)

    def test_patient_name_present(self, built_report):
        assert "Aisha Patel" in JSONExporter().export(built_report)

    def test_risk_level_present(self, built_report):
        assert "MODERATE" in JSONExporter().export(built_report)

    def test_report_id_in_header(self, built_report):
        parsed = json.loads(JSONExporter().export(built_report))
        assert "report_id" in parsed["header"]

    def test_recommendation_count(self, built_report):
        parsed = json.loads(JSONExporter().export(built_report))
        assert parsed["recommendations"]["total_count"] == 3

    def test_ai_insights_present(self, built_report):
        parsed = json.loads(JSONExporter().export(built_report))
        assert parsed["ai_insights"] is not None


class TestCSVExporter:
    def test_returns_string(self, built_report):
        assert isinstance(CSVExporter().export(built_report), str)

    def test_two_rows(self, built_report):
        lines = [l for l in CSVExporter().export(built_report).strip().splitlines() if l]
        assert len(lines) == 2

    def test_header_contains_patient_name_col(self, built_report):
        assert "Patient Name" in CSVExporter().export(built_report)

    def test_data_contains_name(self, built_report):
        assert "Aisha Patel" in CSVExporter().export(built_report)

    def test_data_contains_risk_level(self, built_report):
        assert "MODERATE" in CSVExporter().export(built_report)

    def test_data_contains_count(self, built_report):
        assert "3" in CSVExporter().export(built_report)


class TestPDFExporter:
    def test_returns_bytes(self, built_report):
        assert isinstance(PDFExporter().export(built_report), bytes)

    def test_patient_name(self, built_report):
        assert b"Aisha Patel" in PDFExporter().export(built_report)

    def test_organisation(self, built_report):
        assert b"Aryntra Anveksha" in PDFExporter().export(built_report)

    def test_risk_level(self, built_report):
        assert b"MODERATE" in PDFExporter().export(built_report)

    def test_disclaimer(self, built_report):
        assert b"informational purposes" in PDFExporter().export(built_report)

    def test_recommendation_title(self, built_report):
        assert b"Cardiology Referral" in PDFExporter().export(built_report)

    def test_immediate_tag(self, built_report):
        assert b"IMMEDIATE" in PDFExporter().export(built_report)

    def test_hospital_template(self, built_report):
        assert b"Clinical" in PDFExporter().export(built_report, template_name="hospital")

    def test_government_excludes_ai(self, built_report):
        output = PDFExporter().export(built_report, template_name="government")
        assert b"AI Health Assessment" not in output