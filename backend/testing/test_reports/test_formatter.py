"""BT-106 | Formatter Tests"""

from __future__ import annotations

from datetime import datetime
import pytest

from reports import formatter


class TestFormatAge:
    def test_valid_dob(self):
        assert "years" in formatter.format_age("1990-01-01")

    def test_none(self):
        assert formatter.format_age(None) == "Unknown"

    def test_empty(self):
        assert formatter.format_age("") == "Unknown"

    def test_invalid(self):
        assert formatter.format_age("not-a-date") == "Unknown"

    def test_slash_format(self):
        assert "years" in formatter.format_age("15/06/1990")


class TestFormatRiskLabel:
    @pytest.mark.parametrize("level,keyword", [
        ("LOW",      "No immediate"),
        ("MODERATE", "Follow-up"),
        ("HIGH",     "Prompt"),
        ("CRITICAL", "Immediate"),
    ])
    def test_known_levels(self, level, keyword):
        assert keyword in formatter.format_risk_label(level)

    def test_unknown_includes_level(self):
        assert "UNKNOWN" in formatter.format_risk_label("UNKNOWN")

    def test_case_insensitive(self):
        assert formatter.format_risk_label("low") == formatter.format_risk_label("LOW")


class TestFormatRiskScore:
    def test_one_decimal(self):
        assert formatter.format_risk_score(72.45) == "72.5 / 100"

    def test_zero(self):
        assert formatter.format_risk_score(0) == "0.0 / 100"


class TestFormatConfidence:
    def test_decimal_fraction(self):
        result = formatter.format_confidence(0.87)
        assert "87.0" in result and "%" in result

    def test_percentage_passthrough(self):
        assert "87.3" in formatter.format_confidence(87.3)

    def test_one_is_100(self):
        assert "100.0" in formatter.format_confidence(1.0)


class TestFormatDatetime:
    def test_formatted(self):
        dt = datetime(2024, 3, 15, 9, 30)
        result = formatter.format_datetime(dt)
        assert "15 Mar 2024" in result and "09:30" in result

    def test_none(self):
        assert formatter.format_datetime(None) == "Not recorded"


class TestFormatDuration:
    def test_14_minutes(self):
        start = datetime(2024, 1, 1, 9, 0)
        end   = datetime(2024, 1, 1, 9, 14)
        assert "14 minutes" in formatter.format_duration(start, end)

    def test_singular(self):
        start = datetime(2024, 1, 1, 9, 0)
        end   = datetime(2024, 1, 1, 9, 1)
        assert "1 minute" in formatter.format_duration(start, end)

    def test_none_start(self):
        assert formatter.format_duration(None, datetime.now()) == "Unknown"

    def test_none_end(self):
        assert formatter.format_duration(datetime.now(), None) == "Unknown"

    def test_under_one_minute(self):
        start = datetime(2024, 1, 1, 9, 0, 0)
        end   = datetime(2024, 1, 1, 9, 0, 30)
        assert "Less than" in formatter.format_duration(start, end)


class TestSortRecommendations:
    def test_immediate_first(self):
        items = [
            {"urgency": "ROUTINE",   "priority": 1},
            {"urgency": "IMMEDIATE", "priority": 2},
            {"urgency": "SOON",      "priority": 1},
        ]
        assert formatter.sort_recommendations(items)[0]["urgency"] == "IMMEDIATE"

    def test_routine_last(self):
        items = [
            {"urgency": "ROUTINE", "priority": 1},
            {"urgency": "SOON",    "priority": 1},
        ]
        assert formatter.sort_recommendations(items)[-1]["urgency"] == "ROUTINE"


class TestFormatGender:
    def test_capitalised(self):
        assert formatter.format_gender("female") == "Female"

    def test_none(self):
        assert formatter.format_gender(None) == "Not specified"

    def test_empty(self):
        assert formatter.format_gender("") == "Not specified"