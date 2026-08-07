from __future__ import annotations
from backend.domain.enums import RecommendationPriority, RiskLevel
from backend.domain.recommendation import Recommendation
from backend.utils.helpers import generate_id

_LOW = [
    {
        "title": "Maintain a Healthy Lifestyle",
        "description": (
            "Your screening results indicate a low health risk. Continue maintaining "
            "a balanced diet, regular physical activity, and adequate sleep. "
            "Schedule routine check-ups with your GP annually."
        ),
        "priority": RecommendationPriority.LOW,
    },
    {
        "title": "Stay Hydrated and Active",
        "description": (
            "Aim for at least 150 minutes of moderate-intensity exercise per week "
            "and drink 6-8 glasses of water daily to support long-term health."
        ),
        "priority": RecommendationPriority.LOW,
    },
    {
        "title": "Monitor Your Health Metrics",
        "description": (
            "Track your blood pressure, weight, and blood glucose annually. "
            "Early detection of changes supports better long-term outcomes."
        ),
        "priority": RecommendationPriority.LOW,
    },
]

_MEDIUM = [
    {
        "title": "Schedule a GP Consultation",
        "description": (
            "Your screening results suggest some health risk factors are present. "
            "We recommend booking an appointment with your GP within the next two to four weeks "
            "for a comprehensive health review."
        ),
        "priority": RecommendationPriority.MEDIUM,
    },
    {
        "title": "Review Your Lifestyle Habits",
        "description": (
            "Consider reducing alcohol consumption, quitting smoking if applicable, "
            "and increasing physical activity. Small changes can significantly reduce "
            "medium-term health risks."
        ),
        "priority": RecommendationPriority.MEDIUM,
    },
    {
        "title": "Request Routine Blood Tests",
        "description": (
            "Ask your GP to arrange blood tests including cholesterol, blood glucose, "
            "and kidney function. These results will help clarify your risk profile."
        ),
        "priority": RecommendationPriority.MEDIUM,
    },
]

_HIGH = [
    {
        "title": "Seek Immediate Clinical Evaluation",
        "description": (
            "Your screening results indicate a high health risk. "
            "Please contact your GP urgently or visit your nearest urgent care centre "
            "as soon as possible. Do not delay seeking medical attention."
        ),
        "priority": RecommendationPriority.HIGH,
    },
    {
        "title": "Contact Emergency Services if Symptomatic",
        "description": (
            "If you are currently experiencing chest pain, severe shortness of breath, "
            "or any acute symptoms, call emergency services immediately."
        ),
        "priority": RecommendationPriority.HIGH,
    },
    {
        "title": "Arrange Specialist Referral",
        "description": (
            "Request a referral to an appropriate specialist through your GP. "
            "Depending on your results, this may include a cardiologist, endocrinologist, "
            "or respiratory physician."
        ),
        "priority": RecommendationPriority.HIGH,
    },
]

_CATALOGUE: dict[RiskLevel, list[dict]] = {
    RiskLevel.LOW:    _LOW,
    RiskLevel.MEDIUM: _MEDIUM,
    RiskLevel.HIGH:   _HIGH,
}

def generate_recommendations(assessment_id: str, risk_level: RiskLevel) -> list[Recommendation]:
    if not isinstance(risk_level, RiskLevel):
        raise ValueError(f"risk_level must be a RiskLevel instance, received: {type(risk_level)}")
    templates = _CATALOGUE.get(risk_level, [])
    return [
        Recommendation(
            id=generate_id("rec"),
            assessment_id=assessment_id,
            title=t["title"],
            description=t["description"],
            priority=t["priority"],
        )
        for t in templates
    ]
