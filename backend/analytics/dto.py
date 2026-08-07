"""
dto.py -- Immutable Data Transfer Objects for Dashboard Analytics.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PieChartData:
    labels: tuple[str, ...]
    values: tuple[float, ...]
    def to_dict(self) -> dict[str, Any]:
        return {"labels": list(self.labels), "values": list(self.values)}


@dataclass(frozen=True)
class BarChartData:
    categories: tuple[str, ...]
    values: tuple[float, ...]
    def to_dict(self) -> dict[str, Any]:
        return {"categories": list(self.categories), "values": list(self.values)}


@dataclass(frozen=True)
class LineSeriesData:
    name: str
    values: tuple[float, ...]
    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "values": list(self.values)}


@dataclass(frozen=True)
class LineChartData:
    dates: tuple[str, ...]
    series: tuple[LineSeriesData, ...]
    def to_dict(self) -> dict[str, Any]:
        return {"dates": list(self.dates), "series": [s.to_dict() for s in self.series]}


@dataclass(frozen=True)
class ChartData:
    risk_distribution: PieChartData | None = None
    gender_distribution: PieChartData | None = None
    age_distribution: BarChartData | None = None
    daily_screenings: LineChartData | None = None
    average_score_trend: LineChartData | None = None
    recommendation_frequency: BarChartData | None = None
    ai_usage_trend: LineChartData | None = None
    def to_dict(self) -> dict[str, Any]:
        return {
            "risk_distribution": self.risk_distribution.to_dict() if self.risk_distribution else None,
            "gender_distribution": self.gender_distribution.to_dict() if self.gender_distribution else None,
            "age_distribution": self.age_distribution.to_dict() if self.age_distribution else None,
            "daily_screenings": self.daily_screenings.to_dict() if self.daily_screenings else None,
            "average_score_trend": self.average_score_trend.to_dict() if self.average_score_trend else None,
            "recommendation_frequency": self.recommendation_frequency.to_dict() if self.recommendation_frequency else None,
            "ai_usage_trend": self.ai_usage_trend.to_dict() if self.ai_usage_trend else None,
        }


@dataclass(frozen=True)
class PatientMetrics:
    total_patients: int
    male_count: int
    female_count: int
    other_gender_count: int
    average_age: float
    youngest_age: int | None
    oldest_age: int | None
    def to_dict(self) -> dict[str, Any]:
        return {
            "total_patients": self.total_patients,
            "male_count": self.male_count,
            "female_count": self.female_count,
            "other_gender_count": self.other_gender_count,
            "average_age": round(self.average_age, 1),
            "youngest_age": self.youngest_age,
            "oldest_age": self.oldest_age,
        }


@dataclass(frozen=True)
class ScreeningMetrics:
    total_screenings: int
    completed_screenings: int
    completion_rate: float
    average_score: float
    average_responses_per_session: float
    average_completion_time_sec: float | None
    def to_dict(self) -> dict[str, Any]:
        return {
            "total_screenings": self.total_screenings,
            "completed_screenings": self.completed_screenings,
            "completion_rate": round(self.completion_rate, 4),
            "average_score": round(self.average_score, 2),
            "average_responses_per_session": round(self.average_responses_per_session, 2),
            "average_completion_time_sec": round(self.average_completion_time_sec, 2) if self.average_completion_time_sec is not None else None,
        }


@dataclass(frozen=True)
class RiskMetrics:
    total_assessments: int
    low_risk_count: int
    medium_risk_count: int
    high_risk_count: int
    average_risk: float
    high_risk_pct: float
    def to_dict(self) -> dict[str, Any]:
        return {
            "total_assessments": self.total_assessments,
            "low_risk_count": self.low_risk_count,
            "medium_risk_count": self.medium_risk_count,
            "high_risk_count": self.high_risk_count,
            "average_risk": round(self.average_risk, 2),
            "high_risk_pct": round(self.high_risk_pct, 4),
        }


@dataclass(frozen=True)
class AIMetrics:
    total_ai_assessments: int
    ai_usage_pct: float
    average_confidence: float
    ollama_count: int
    openai_count: int
    def to_dict(self) -> dict[str, Any]:
        return {
            "total_ai_assessments": self.total_ai_assessments,
            "ai_usage_pct": round(self.ai_usage_pct, 4),
            "average_confidence": round(self.average_confidence, 4),
            "ollama_count": self.ollama_count,
            "openai_count": self.openai_count,
        }


@dataclass(frozen=True)
class RecommendationMetrics:
    total_recommendations: int
    average_recommendations_per_session: float
    most_common_category: str | None
    def to_dict(self) -> dict[str, Any]:
        return {
            "total_recommendations": self.total_recommendations,
            "average_recommendations_per_session": round(self.average_recommendations_per_session, 2),
            "most_common_category": self.most_common_category,
        }


@dataclass(frozen=True)
class DailyPoint:
    date: str
    value: float
    def to_dict(self) -> dict[str, Any]:
        return {"date": self.date, "value": self.value}


@dataclass(frozen=True)
class TrendMetrics:
    screenings_per_day: tuple[DailyPoint, ...]
    new_patients_per_day: tuple[DailyPoint, ...]
    average_score_trend: tuple[DailyPoint, ...]
    risk_trend: tuple[DailyPoint, ...]
    ai_usage_trend: tuple[DailyPoint, ...]
    def to_dict(self) -> dict[str, Any]:
        return {
            "screenings_per_day": [p.to_dict() for p in self.screenings_per_day],
            "new_patients_per_day": [p.to_dict() for p in self.new_patients_per_day],
            "average_score_trend": [p.to_dict() for p in self.average_score_trend],
            "risk_trend": [p.to_dict() for p in self.risk_trend],
            "ai_usage_trend": [p.to_dict() for p in self.ai_usage_trend],
        }


@dataclass(frozen=True)
class DistributionEntry:
    label: str
    count: int
    pct: float
    def to_dict(self) -> dict[str, Any]:
        return {"label": self.label, "count": self.count, "pct": round(self.pct, 4)}


@dataclass(frozen=True)
class StatisticsData:
    risk_distribution: tuple[DistributionEntry, ...]
    gender_distribution: tuple[DistributionEntry, ...]
    age_distribution: tuple[DistributionEntry, ...]
    category_distribution: tuple[DistributionEntry, ...]
    recommendation_frequency: tuple[DistributionEntry, ...]
    def to_dict(self) -> dict[str, Any]:
        return {
            "risk_distribution": [e.to_dict() for e in self.risk_distribution],
            "gender_distribution": [e.to_dict() for e in self.gender_distribution],
            "age_distribution": [e.to_dict() for e in self.age_distribution],
            "category_distribution": [e.to_dict() for e in self.category_distribution],
            "recommendation_frequency": [e.to_dict() for e in self.recommendation_frequency],
        }


@dataclass(frozen=True)
class RecentScreeningEntry:
    session_id: str
    patient_name: str
    date: str
    risk_level: str | None
    score: float | None
    status: str
    def to_dict(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "patient_name": self.patient_name,
            "date": self.date,
            "risk_level": self.risk_level,
            "score": self.score,
            "status": self.status,
        }


@dataclass(frozen=True)
class DashboardSummary:
    total_patients: int
    total_screenings: int
    average_risk: float
    high_risk_pct: float
    ai_usage_pct: float
    average_score: float
    completion_rate: float
    generated_at: str
    def to_dict(self) -> dict[str, Any]:
        return {
            "total_patients": self.total_patients,
            "total_screenings": self.total_screenings,
            "average_risk": round(self.average_risk, 2),
            "high_risk_pct": round(self.high_risk_pct, 4),
            "ai_usage_pct": round(self.ai_usage_pct, 4),
            "average_score": round(self.average_score, 2),
            "completion_rate": round(self.completion_rate, 4),
            "generated_at": self.generated_at,
        }


@dataclass(frozen=True)
class DashboardData:
    summary: DashboardSummary
    patient_metrics: PatientMetrics
    screening_metrics: ScreeningMetrics
    risk_metrics: RiskMetrics
    ai_metrics: AIMetrics
    recommendation_metrics: RecommendationMetrics
    statistics: StatisticsData
    trends: TrendMetrics
    charts: ChartData
    recent_screenings: tuple[RecentScreeningEntry, ...]
    def to_dict(self) -> dict[str, Any]:
        return {
            "summary": self.summary.to_dict(),
            "patient_metrics": self.patient_metrics.to_dict(),
            "screening_metrics": self.screening_metrics.to_dict(),
            "risk_metrics": self.risk_metrics.to_dict(),
            "ai_metrics": self.ai_metrics.to_dict(),
            "recommendation_metrics": self.recommendation_metrics.to_dict(),
            "statistics": self.statistics.to_dict(),
            "trends": self.trends.to_dict(),
            "charts": self.charts.to_dict(),
            "recent_screenings": [r.to_dict() for r in self.recent_screenings],
        }


@dataclass(frozen=True)
class DashboardExport:
    generated_at: str
    summary: DashboardSummary
    statistics: StatisticsData
    trends: TrendMetrics
    raw_rows: tuple[dict[str, Any], ...]
    def to_dict(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at,
            "summary": self.summary.to_dict(),
            "statistics": self.statistics.to_dict(),
            "trends": self.trends.to_dict(),
            "raw_rows": list(self.raw_rows),
        }