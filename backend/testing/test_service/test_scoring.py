from __future__ import annotations
import pytest
from backend.domain.enums import AnswerType, QuestionCategory, RiskLevel
from backend.domain.question import ScreeningQuestion
from backend.domain.response import PatientResponse
from backend.services.scoring import calculate_total_score, determine_risk, score_response

def make_question(**overrides) -> ScreeningQuestion:
    defaults = {
        "id": "q_001", "question": "Do you smoke?",
        "category": QuestionCategory.LIFESTYLE, "answer_type": AnswerType.YES_NO,
        "weight": 10.0, "required": True, "order": 1,
    }
    defaults.update(overrides)
    return ScreeningQuestion(**defaults)

def make_response(**overrides) -> PatientResponse:
    defaults = {"id": "resp_001", "session_id": "ses_001", "question_id": "q_001", "answer": "yes"}
    defaults.update(overrides)
    return PatientResponse(**defaults)

class TestScoreResponseYesNo:
    def test_yes_returns_full_weight(self):
        assert score_response(make_response(answer="yes"), make_question(weight=10.0)) == 10.0

    def test_no_returns_zero(self):
        assert score_response(make_response(answer="no"), make_question(weight=10.0)) == 0.0

    def test_case_insensitive_yes(self):
        assert score_response(make_response(answer="YES"), make_question(weight=10.0)) == 10.0

    def test_case_insensitive_no(self):
        assert score_response(make_response(answer="NO"), make_question(weight=10.0)) == 0.0

class TestScoreResponseScale:
    def test_max_scale_returns_full_weight(self):
        q = make_question(answer_type=AnswerType.SCALE, weight=20.0)
        assert score_response(make_response(answer="10"), q) == pytest.approx(20.0)

    def test_half_scale_returns_half_weight(self):
        q = make_question(answer_type=AnswerType.SCALE, weight=20.0)
        assert score_response(make_response(answer="5"), q) == pytest.approx(10.0)

    def test_zero_scale_returns_zero(self):
        q = make_question(answer_type=AnswerType.SCALE, weight=20.0)
        assert score_response(make_response(answer="0"), q) == 0.0

    def test_invalid_scale_returns_zero(self):
        q = make_question(answer_type=AnswerType.SCALE, weight=20.0)
        assert score_response(make_response(answer="abc"), q) == 0.0

    def test_above_max_clamped(self):
        q = make_question(answer_type=AnswerType.SCALE, weight=20.0)
        assert score_response(make_response(answer="15"), q) == pytest.approx(20.0)

class TestScoreResponseNumeric:
    def test_value_below_weight(self):
        q = make_question(answer_type=AnswerType.NUMERIC, weight=30.0)
        assert score_response(make_response(answer="15"), q) == pytest.approx(15.0)

    def test_value_above_weight_capped(self):
        q = make_question(answer_type=AnswerType.NUMERIC, weight=30.0)
        assert score_response(make_response(answer="50"), q) == pytest.approx(30.0)

    def test_invalid_numeric_returns_zero(self):
        q = make_question(answer_type=AnswerType.NUMERIC, weight=30.0)
        assert score_response(make_response(answer="abc"), q) == 0.0

class TestScoreResponseText:
    def test_text_always_returns_zero(self):
        q = make_question(answer_type=AnswerType.TEXT, weight=10.0)
        assert score_response(make_response(answer="Some long text answer."), q) == 0.0

class TestScoreResponseChoice:
    def test_first_option_returns_full_weight(self):
        q = make_question(answer_type=AnswerType.CHOICE, weight=15.0, options=["Daily", "Weekly", "Never"])
        assert score_response(make_response(answer="daily"), q) == 15.0

    def test_other_option_returns_zero(self):
        q = make_question(answer_type=AnswerType.CHOICE, weight=15.0, options=["Daily", "Weekly", "Never"])
        assert score_response(make_response(answer="weekly"), q) == 0.0

class TestCalculateTotalScore:
    def test_sums_all_scores(self):
        r1 = make_response(id="r1", answer="yes")
        r2 = make_response(id="r2", answer="no")
        r1.apply_score(10.0)
        r2.apply_score(5.0)
        assert calculate_total_score([r1, r2]) == pytest.approx(15.0)

    def test_unscored_responses_contribute_zero(self):
        r1 = make_response(id="r1", answer="yes")
        r1.apply_score(10.0)
        r2 = make_response(id="r2", answer="no")
        assert calculate_total_score([r1, r2]) == pytest.approx(10.0)

    def test_empty_list_returns_zero(self):
        assert calculate_total_score([]) == 0.0

class TestDetermineRisk:
    def test_low_score_is_low_risk(self):
        assert determine_risk(12.0) == RiskLevel.LOW

    def test_medium_score_is_medium_risk(self):
        assert determine_risk(45.0) == RiskLevel.MEDIUM

    def test_high_score_is_high_risk(self):
        assert determine_risk(70.0) == RiskLevel.HIGH

    def test_zero_score(self):
        assert isinstance(determine_risk(0.0), RiskLevel)
