"""
charts.py -- Converts analytics DTOs into chart-ready payloads.
"""

from __future__ import annotations
from backend.analytics.dto import (
    BarChartData, ChartData, LineChartData, LineSeriesData,
    PieChartData, StatisticsData, TrendMetrics,
)


def build_risk_pie(statistics: StatisticsData) -> PieChartData:
    e = statistics.risk_distribution
    return PieChartData(labels=tuple(x.label.capitalize() for x in e), values=tuple(float(x.count) for x in e))


def build_gender_pie(statistics: StatisticsData) -> PieChartData:
    e = statistics.gender_distribution
    return PieChartData(labels=tuple(x.label.capitalize() for x in e), values=tuple(float(x.count) for x in e))


def build_age_bar(statistics: StatisticsData) -> BarChartData:
    e = statistics.age_distribution
    return BarChartData(categories=tuple(x.label for x in e), values=tuple(float(x.count) for x in e))


def build_recommendation_frequency_bar(statistics: StatisticsData) -> BarChartData:
    e = statistics.recommendation_frequency
    return BarChartData(categories=tuple(x.label for x in e), values=tuple(float(x.count) for x in e))


def build_daily_screenings_line(trends: TrendMetrics) -> LineChartData:
    pts = trends.screenings_per_day
    return LineChartData(dates=tuple(p.date for p in pts), series=(LineSeriesData(name="Screenings", values=tuple(p.value for p in pts)),))


def build_average_score_trend_line(trends: TrendMetrics) -> LineChartData:
    pts = trends.average_score_trend
    return LineChartData(dates=tuple(p.date for p in pts), series=(LineSeriesData(name="Average Score", values=tuple(p.value for p in pts)),))


def build_ai_usage_trend_line(trends: TrendMetrics) -> LineChartData:
    pts = trends.ai_usage_trend
    return LineChartData(dates=tuple(p.date for p in pts), series=(LineSeriesData(name="AI Usage %", values=tuple(p.value for p in pts)),))


def build_chart_data(statistics: StatisticsData, trends: TrendMetrics) -> ChartData:
    return ChartData(
        risk_distribution=build_risk_pie(statistics),
        gender_distribution=build_gender_pie(statistics),
        age_distribution=build_age_bar(statistics),
        daily_screenings=build_daily_screenings_line(trends),
        average_score_trend=build_average_score_trend_line(trends),
        recommendation_frequency=build_recommendation_frequency_bar(statistics),
        ai_usage_trend=build_ai_usage_trend_line(trends),
    )