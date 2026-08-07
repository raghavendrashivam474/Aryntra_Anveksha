"""Unit tests for charts.py"""
import pytest
from backend.analytics.dto import DistributionEntry, StatisticsData, DailyPoint, TrendMetrics
from backend.analytics.charts import (
    build_risk_pie, build_gender_pie, build_age_bar,
    build_recommendation_frequency_bar, build_daily_screenings_line,
    build_average_score_trend_line, build_ai_usage_trend_line, build_chart_data,
)

def _e(labels, counts):
    total = sum(counts)
    return tuple(DistributionEntry(l, c, c/total if total else 0.0) for l, c in zip(labels, counts))

def _stats():
    return StatisticsData(
        risk_distribution=_e(["low","medium","high"], [3,5,2]),
        gender_distribution=_e(["male","female"], [6,4]),
        age_distribution=_e(["18-30","31-45"], [4,6]),
        category_distribution=_e(["high","low"], [5,5]),
        recommendation_frequency=_e(["Walk daily","Drink water"], [8,2]),
    )

def _trends(n=7):
    pts = tuple(DailyPoint(f"2024-01-{i+1:02d}", float(i)) for i in range(n))
    return TrendMetrics(pts, pts, pts, pts, pts)

class TestPieCharts:
    def test_risk(self):
        p = build_risk_pie(_stats())
        assert len(p.labels) == len(p.values) and "labels" in p.to_dict()
    def test_gender(self):
        p = build_gender_pie(_stats())
        assert "Male" in p.labels

class TestBarCharts:
    def test_age(self):
        b = build_age_bar(_stats())
        assert len(b.categories) == len(b.values)
    def test_rec(self): assert len(build_recommendation_frequency_bar(_stats()).categories) > 0

class TestLineCharts:
    def test_daily(self):
        l = build_daily_screenings_line(_trends(7))
        assert len(l.dates) == 7 and l.series[0].name == "Screenings"
    def test_score(self): assert len(build_average_score_trend_line(_trends(14)).dates) == 14
    def test_ai(self): assert len(build_ai_usage_trend_line(_trends(30)).series[0].values) == 30

class TestBuildChartData:
    def test_all_populated(self):
        c = build_chart_data(_stats(), _trends())
        assert c.risk_distribution and c.gender_distribution and c.daily_screenings
    def test_to_dict(self):
        d = build_chart_data(_stats(), _trends()).to_dict()
        assert "risk_distribution" in d and "daily_screenings" in d