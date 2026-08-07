"""
statistics.py -- Distribution calculations aligned to actual domain.
"""

from __future__ import annotations
from collections import Counter
from typing import Any, Sequence

from backend.analytics.dto import DistributionEntry, StatisticsData
from backend.analytics.metrics import _normalise_gender, _get_risk_level_str, _get_priority_str


def _build_distribution(counter: Counter, total: int, order: list[str] | None = None) -> tuple[DistributionEntry, ...]:
    if order:
        keys = [k for k in order if k in counter] + sorted(k for k in counter if k not in order)
    else:
        keys = sorted(counter.keys(), key=lambda k: -counter[k])
    return tuple(DistributionEntry(label=k, count=counter[k], pct=counter[k] / total if total else 0.0) for k in keys)


def compute_risk_distribution(assessments: Sequence[Any]) -> tuple[DistributionEntry, ...]:
    counter: Counter = Counter()
    for a in assessments:
        counter[_get_risk_level_str(a) or "unknown"] += 1
    return _build_distribution(counter, total=len(assessments), order=["low", "medium", "high"])


def compute_gender_distribution(patients: Sequence[Any]) -> tuple[DistributionEntry, ...]:
    counter: Counter = Counter()
    for p in patients:
        counter[_normalise_gender(p) or "unknown"] += 1
    return _build_distribution(counter, total=len(patients), order=["male", "female", "other"])


_AGE_BUCKETS: list[tuple[str, int, int]] = [
    ("0-17", 0, 17), ("18-30", 18, 30), ("31-45", 31, 45),
    ("46-60", 46, 60), ("61-75", 61, 75), ("76+", 76, 999),
]


def compute_age_distribution(patients: Sequence[Any]) -> tuple[DistributionEntry, ...]:
    counter: Counter = Counter({label: 0 for label, *_ in _AGE_BUCKETS})
    unknown = 0
    for p in patients:
        age = getattr(p, "age", None)
        if age is None or not isinstance(age, int) or isinstance(age, bool):
            unknown += 1
            continue
        placed = False
        for label, lo, hi in _AGE_BUCKETS:
            if lo <= age <= hi:
                counter[label] += 1
                placed = True
                break
        if not placed:
            unknown += 1
    if unknown:
        counter["unknown"] = unknown
    order = [label for label, *_ in _AGE_BUCKETS] + ["unknown"]
    return _build_distribution(counter, total=len(patients), order=order)


def compute_category_distribution(recommendations: Sequence[Any]) -> tuple[DistributionEntry, ...]:
    counter: Counter = Counter()
    for r in recommendations:
        counter[_get_priority_str(r) or "uncategorised"] += 1
    return _build_distribution(counter, total=len(recommendations))


def compute_recommendation_frequency(recommendations: Sequence[Any], top_n: int = 10) -> tuple[DistributionEntry, ...]:
    counter: Counter = Counter()
    for r in recommendations:
        title = str(getattr(r, "title", "") or "").strip()
        if not title:
            title = str(getattr(r, "description", "") or "").strip()[:60]
        if not title:
            title = "unnamed"
        counter[title] += 1
    sub = Counter(dict(counter.most_common(top_n)))
    return _build_distribution(sub, total=len(recommendations))


def compute_statistics(patients: Sequence[Any], assessments: Sequence[Any], recommendations: Sequence[Any]) -> StatisticsData:
    return StatisticsData(
        risk_distribution=compute_risk_distribution(assessments),
        gender_distribution=compute_gender_distribution(patients),
        age_distribution=compute_age_distribution(patients),
        category_distribution=compute_category_distribution(recommendations),
        recommendation_frequency=compute_recommendation_frequency(recommendations),
    )