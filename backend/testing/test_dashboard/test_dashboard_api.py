"""Integration tests for GET /dashboard/* endpoints."""
import pytest
from datetime import datetime, timezone
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from fastapi import FastAPI
from backend.api.dashboard import router, _get_service
from backend.analytics.dto import (
    AIMetrics, BarChartData, ChartData, DashboardData, DashboardExport,
    DashboardSummary, DailyPoint, DistributionEntry, LineChartData,
    LineSeriesData, PatientMetrics, PieChartData, RecentScreeningEntry,
    RecommendationMetrics, RiskMetrics, ScreeningMetrics, StatisticsData, TrendMetrics,
)

def _iso(): return datetime.now(tz=timezone.utc).isoformat()
def _e(labels, counts):
    total = sum(counts)
    return tuple(DistributionEntry(l, c, c/total if total else 0.0) for l, c in zip(labels, counts))

def _summary(): return DashboardSummary(10, 25, 45.0, 0.2, 0.6, 52.0, 0.88, _iso())
def _statistics():
    return StatisticsData(_e(["low","medium","high"],[5,3,2]), _e(["male","female"],[6,4]),
                          _e(["18-30","31-45"],[4,6]), _e(["high","low"],[5,5]), _e(["Walk","Sleep"],[8,2]))
def _trends():
    pts = (DailyPoint("2024-01-01", 1.0), DailyPoint("2024-01-02", 2.0))
    return TrendMetrics(pts, pts, pts, pts, pts)
def _charts():
    pie = PieChartData(("Low","High"), (7.0, 3.0))
    bar = BarChartData(("18-30",), (5.0,))
    line = LineChartData(("2024-01-01",), (LineSeriesData("Screenings", (3.0,)),))
    return ChartData(pie, pie, bar, line, line, bar, line)
def _dashboard():
    return DashboardData(
        _summary(), PatientMetrics(10, 6, 4, 0, 35.0, 18, 70),
        ScreeningMetrics(25, 22, 0.88, 52.0, 8.0, 300.0),
        RiskMetrics(25, 10, 10, 5, 45.0, 0.2),
        AIMetrics(15, 0.6, 0.82, 10, 5),
        RecommendationMetrics(50, 2.0, "high"),
        _statistics(), _trends(), _charts(),
        (RecentScreeningEntry("s1", "Test User", "2024-01-01", "medium", 60.0, "completed"),),
    )

@pytest.fixture
def client():
    app = FastAPI(); app.include_router(router)
    mock = MagicMock()
    mock.get_dashboard.return_value = _dashboard()
    mock.get_export.return_value = DashboardExport(_iso(), _summary(), _statistics(), _trends(), ({"session_id": "s1", "score": 60.0},))
    app.dependency_overrides[_get_service] = lambda: mock
    return TestClient(app)

class TestSummary:
    def test_200(self, client): assert client.get("/dashboard/summary").status_code == 200
    def test_keys(self, client):
        d = client.get("/dashboard/summary").json()
        for k in ("total_patients", "total_screenings", "average_risk", "high_risk_pct", "ai_usage_pct", "completion_rate"):
            assert k in d
    def test_values(self, client):
        d = client.get("/dashboard/summary").json()
        assert d["total_patients"] == 10 and d["total_screenings"] == 25

class TestStatistics:
    def test_200(self, client): assert client.get("/dashboard/statistics").status_code == 200
    def test_keys(self, client):
        d = client.get("/dashboard/statistics").json()
        assert "risk_distribution" in d and "gender_distribution" in d

class TestCharts:
    def test_200(self, client): assert client.get("/dashboard/charts").status_code == 200
    def test_keys(self, client):
        d = client.get("/dashboard/charts").json()
        assert "risk_distribution" in d and "daily_screenings" in d

class TestTrends:
    def test_200(self, client): assert client.get("/dashboard/trends").status_code == 200
    def test_days(self, client): assert client.get("/dashboard/trends?days=14").status_code == 200
    def test_bad_days(self, client): assert client.get("/dashboard/trends?days=3").status_code == 422
    def test_keys(self, client):
        d = client.get("/dashboard/trends").json()
        assert "screenings_per_day" in d and "risk_trend" in d

class TestExport:
    def test_200(self, client): assert client.get("/dashboard/export").status_code == 200
    def test_keys(self, client):
        d = client.get("/dashboard/export").json()
        assert "raw_rows" in d and "generated_at" in d