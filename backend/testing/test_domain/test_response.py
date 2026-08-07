"""
test_response.py
----------------
Unit tests for backend.domain.response.PatientResponse
"""

from __future__ import annotations

import pytest

from backend.domain.response import PatientResponse


def make_response(**overrides) -> PatientResponse:
    defaults = {
        "id": "resp_001",
        "session_id": "ses_001",
        "question_id": "q_001",
        "answer": "yes",
    }
    defaults.update(overrides)
    return PatientResponse(**defaults)


class TestPatientResponseValidConstruction:

    def test_basic_construction(self):
        r = make_response()
        assert r.id == "resp_001"
        assert r.session_id == "ses_001"
        assert r.question_id == "q_001"
        assert r.answer == "yes"

    def test_score_defaults_to_none(self):
        r = make_response()
        assert r.score is None

    def test_construction_with_score(self):
        r = make_response(score=10.0)
        assert r.score == 10.0

    def test_score_zero_is_valid(self):
        r = make_response(score=0.0)
        assert r.score == 0.0


class TestPatientResponseValidation:

    def test_empty_id_raises(self):
        with pytest.raises(ValueError, match="id"):
            make_response(id="")

    def test_empty_session_id_raises(self):
        with pytest.raises(ValueError, match="session_id"):
            make_response(session_id="")

    def test_empty_question_id_raises(self):
        with pytest.raises(ValueError, match="question_id"):
            make_response(question_id="")

    def test_empty_answer_raises(self):
        with pytest.raises(ValueError, match="answer"):
            make_response(answer="")

    def test_whitespace_answer_raises(self):
        with pytest.raises(ValueError, match="answer"):
            make_response(answer="   ")

    def test_negative_score_raises(self):
        with pytest.raises(ValueError, match="score"):
            make_response(score=-1.0)

    def test_bool_score_raises(self):
        with pytest.raises(ValueError, match="score"):
            make_response(score=True)

    def test_string_score_raises(self):
        with pytest.raises(ValueError, match="score"):
            make_response(score="10")


class TestPatientResponseBehaviour:

    def test_is_scored_false_initially(self):
        r = make_response()
        assert r.is_scored() is False

    def test_is_scored_true_after_apply(self):
        r = make_response()
        r.apply_score(15.0)
        assert r.is_scored() is True

    def test_apply_score_sets_score(self):
        r = make_response()
        r.apply_score(15.0)
        assert r.score == 15.0

    def test_apply_score_zero(self):
        r = make_response()
        r.apply_score(0.0)
        assert r.score == 0.0

    def test_apply_negative_score_raises(self):
        r = make_response()
        with pytest.raises(ValueError, match=">= 0"):
            r.apply_score(-5.0)

    def test_apply_bool_score_raises(self):
        r = make_response()
        with pytest.raises(ValueError, match="numeric"):
            r.apply_score(True)

    def test_apply_string_score_raises(self):
        r = make_response()
        with pytest.raises(ValueError, match="numeric"):
            r.apply_score("ten")

    def test_to_dict_keys(self):
        r = make_response(score=10.0)
        d = r.to_dict()
        expected = {"id", "session_id", "question_id", "answer", "score"}
        assert set(d.keys()) == expected

    def test_to_dict_score_value(self):
        r = make_response(score=10.0)
        d = r.to_dict()
        assert d["score"] == 10.0

    def test_to_dict_score_none_when_unscored(self):
        r = make_response()
        d = r.to_dict()
        assert d["score"] is None
