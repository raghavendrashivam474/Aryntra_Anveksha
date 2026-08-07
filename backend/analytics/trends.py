"""
trends.py -- Time-series daily trend calculations aligned to actual domain.

ScreeningSession uses .started_at (not .created_at).
Patient uses .created_at.
"""

from __future__ import annotations
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from typing import Any, Sequence

from backend.analytics.dto import DailyPoint, TrendMetrics
from backend.analytics.metrics import _get_risk_level_str, _get_score


def _to_date(value: Any) -> date | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value).date()
        except ValueError:
            return None
    return None


def _date_range(start: date, end: date) -> list[date]:
    if start > end:
        return []
    days: list[date] = []
    cur = start
    while cur <= end:
        days.append(cur)
        cur += timedelta(days=1)
    return days


def _iso(d: date) -> str:
    return d.isoformat()


def _window(days: int = 30) -> tuple[date, date]:
    today = datetime.now(tz=timezone.utc).date()
    return today - timedelta(days=days - 1), today


def _session_date(s: Any) -> date | None:
    """Get date from session - tries started_at then created_at."""
    d = _to_date(getattr(s, "started_at", None))
    if d is None:
        d = _to_date(getattr(s, "created_at", None))
    return d


def compute_screenings_per_day(sessions: Sequence[Any], days: int = 30) -> tuple[DailyPoint, ...]:
    start, end = _window(days)
    counter: dict[date, int] = defaultdict(int)
    for s in sessions:
        d = _session_date(s)
        if d and start <= d <= end:
            counter[d] += 1
    return tuple(DailyPoint(date=_iso(d), value=float(counter.get(d, 0))) for d in _date_range(start, end))


def compute_new_patients_per_day(patients: Sequence[Any], days: int = 30) -> tuple[DailyPoint, ...]:
    start, end = _window(days)
    counter: dict[date, int] = defaultdict(int)
    for p in patients:
        d = _to_date(getattr(p, "created_at", None))
        if d and start <= d <= end:
            counter[d] += 1
    return tuple(DailyPoint(date=_iso(d), value=float(counter.get(d, 0))) for d in _date_range(start, end))


def compute_average_score_trend(sessions: Sequence[Any], assessments: Sequence[Any], days: int = 30) -> tuple[DailyPoint, ...]:
    session_dates: dict[Any, date] = {}
    for s in sessions:
        d = _session_date(s)
        sid = getattr(s, "id", None)
        if d and sid is not None:
            session_dates[sid] = d
    start, end = _window(days)
    daily_scores: dict[date, list[float]] = defaultdict(list)
    for a in assessments:
        sid = getattr(a, "session_id", None)
        score = _get_score(a)
        d = session_dates.get(sid)
        if d and score is not None and start <= d <= end:
            daily_scores[d].append(score)
    return tuple(
        DailyPoint(date=_iso(d), value=round(sum(daily_scores[d]) / len(daily_scores[d]), 2) if daily_scores.get(d) else 0.0)
        for d in _date_range(start, end)
    )


def compute_risk_trend(sessions: Sequence[Any], assessments: Sequence[Any], days: int = 30) -> tuple[DailyPoint, ...]:
    session_dates: dict[Any, date] = {}
    for s in sessions:
        d = _session_date(s)
        sid = getattr(s, "id", None)
        if d and sid is not None:
            session_dates[sid] = d
    start, end = _window(days)
    daily_total: dict[date, int] = defaultdict(int)
    daily_high: dict[date, int] = defaultdict(int)
    for a in assessments:
        sid = getattr(a, "session_id", None)
        d = session_dates.get(sid)
        if d and start <= d <= end:
            daily_total[d] += 1
            if _get_risk_level_str(a) == "high":
                daily_high[d] += 1
    return tuple(
        DailyPoint(date=_iso(d), value=round(daily_high[d] / daily_total[d], 4) if daily_total.get(d) else 0.0)
        for d in _date_range(start, end)
    )


def compute_ai_usage_trend(sessions: Sequence[Any], ai_assessments: Sequence[Any], days: int = 30) -> tuple[DailyPoint, ...]:
    session_dates: dict[Any, date] = {}
    for s in sessions:
        d = _session_date(s)
        sid = getattr(s, "id", None)
        if d and sid is not None:
            session_dates[sid] = d
    ai_sids: set[Any] = {getattr(a, "session_id", None) for a in ai_assessments}
    start, end = _window(days)
    daily_total: dict[date, int] = defaultdict(int)
    daily_ai: dict[date, int] = defaultdict(int)
    for s in sessions:
        sid = getattr(s, "id", None)
        d = session_dates.get(sid)
        if d and start <= d <= end:
            daily_total[d] += 1
            if sid in ai_sids:
                daily_ai[d] += 1
    return tuple(
        DailyPoint(date=_iso(d), value=round(daily_ai[d] / daily_total[d], 4) if daily_total.get(d) else 0.0)
        for d in _date_range(start, end)
    )


def compute_trends(patients: Sequence[Any], sessions: Sequence[Any], assessments: Sequence[Any], ai_assessments: Sequence[Any], days: int = 30) -> TrendMetrics:
    return TrendMetrics(
        screenings_per_day=compute_screenings_per_day(sessions, days),
        new_patients_per_day=compute_new_patients_per_day(patients, days),
        average_score_trend=compute_average_score_trend(sessions, assessments, days),
        risk_trend=compute_risk_trend(sessions, assessments, days),
        ai_usage_trend=compute_ai_usage_trend(sessions, ai_assessments, days),
    )