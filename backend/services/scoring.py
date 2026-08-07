from __future__ import annotations
from backend.domain.enums import AnswerType, RiskLevel
from backend.domain.question import ScreeningQuestion
from backend.domain.response import PatientResponse
from backend.domain.assessment import classify_risk

_SCALE_MAX: int = 10

def score_response(response: PatientResponse, question: ScreeningQuestion) -> float:
    answer = response.answer.strip().lower()
    if question.answer_type == AnswerType.YES_NO:
        return question.weight if answer == "yes" else 0.0
    if question.answer_type == AnswerType.SCALE:
        try:
            value = float(answer)
            value = max(0.0, min(value, _SCALE_MAX))
            return (value / _SCALE_MAX) * question.weight
        except (ValueError, TypeError):
            return 0.0
    if question.answer_type == AnswerType.NUMERIC:
        try:
            value = float(answer)
            value = max(0.0, value)
            return min(value, question.weight)
        except (ValueError, TypeError):
            return 0.0
    if question.answer_type == AnswerType.CHOICE:
        if question.options and len(question.options) > 0:
            return question.weight if answer == question.options[0].lower() else 0.0
        return 0.0
    return 0.0

def calculate_total_score(responses: list[PatientResponse]) -> float:
    return sum(r.score for r in responses if r.score is not None)

def determine_risk(total_score: float) -> RiskLevel:
    return classify_risk(total_score)
