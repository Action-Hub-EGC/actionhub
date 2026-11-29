"""Unit tests for the totals and monthly stats of a dataset (#70).

The repository is replaced by a fake, so these tests need neither the Flask
app nor the database. ``test_stats.py`` checks the query and the endpoint.
"""

from datetime import datetime, timezone

import pytest

from app.features.metrics.services import DatasetCounterService

pytestmark = pytest.mark.unit

TODAY = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)


class FakeStatsRepository:
    def __init__(self, monthly=None):
        self._monthly = monthly or {}

    def counts(self, dataset_ids):
        ids = list(dataset_ids)
        totals = {"downloads": 0, "views": 0}
        for counts in self._monthly.values():
            totals["downloads"] += counts.get("downloads", 0)
            totals["views"] += counts.get("views", 0)
        return {dataset_id: totals for dataset_id in ids if self._monthly}

    def monthly_counts(self, dataset_id):
        return self._monthly


def _stats(monthly=None, created_at=datetime(2026, 8, 3), today=TODAY):
    return DatasetCounterService(FakeStatsRepository(monthly)).stats(7, created_at, today=today)


def test_monthly_goes_from_the_creation_month_to_today_with_quiet_months_at_zero():
    stats = _stats({(2026, 8): {"downloads": 1, "views": 4}, (2026, 10): {"views": 2}})

    assert stats["dataset_id"] == 7
    assert stats["monthly"] == [
        {"month": "2026-08", "downloads": 1, "views": 4},
        {"month": "2026-09", "downloads": 0, "views": 0},
        {"month": "2026-10", "downloads": 0, "views": 2},
        {"month": "2026-11", "downloads": 0, "views": 0},
    ]


def test_total_is_the_counter_and_the_months_add_up_to_it():
    stats = _stats({(2026, 8): {"downloads": 1, "views": 4}, (2026, 11): {"downloads": 2, "views": 1}})

    assert stats["total"] == {"downloads": 3, "views": 5}
    assert sum(month["downloads"] for month in stats["monthly"]) == stats["total"]["downloads"]
    assert sum(month["views"] for month in stats["monthly"]) == stats["total"]["views"]


def test_a_dataset_without_activity_has_zero_totals_and_zero_months():
    stats = _stats(created_at=datetime(2026, 10, 30))

    assert stats["total"] == {"downloads": 0, "views": 0}
    assert stats["monthly"] == [
        {"month": "2026-10", "downloads": 0, "views": 0},
        {"month": "2026-11", "downloads": 0, "views": 0},
    ]


def test_a_dataset_created_this_month_has_a_single_month():
    stats = _stats({(2026, 11): {"downloads": 1}}, created_at=datetime(2026, 11, 1))

    assert stats["monthly"] == [{"month": "2026-11", "downloads": 1, "views": 0}]


def test_the_series_crosses_the_year_boundary():
    stats = _stats(created_at=datetime(2025, 11, 15), today=datetime(2026, 2, 1, tzinfo=timezone.utc))

    assert [month["month"] for month in stats["monthly"]] == ["2025-11", "2025-12", "2026-01", "2026-02"]


def test_records_outside_the_range_widen_it_so_nothing_is_lost():
    # A record older than the dataset (imported data) and one after "today" (clock skew).
    stats = _stats({(2026, 7): {"views": 1}, (2026, 12): {"downloads": 1}}, created_at=datetime(2026, 9, 1))

    assert [month["month"] for month in stats["monthly"]] == [
        "2026-07",
        "2026-08",
        "2026-09",
        "2026-10",
        "2026-11",
        "2026-12",
    ]
    assert stats["total"] == {"downloads": 1, "views": 1}


def test_naive_and_aware_dates_give_the_same_series():
    naive = _stats(created_at=datetime(2026, 10, 1), today=datetime(2026, 11, 20, 12))
    aware = _stats(created_at=datetime(2026, 10, 1, tzinfo=timezone.utc), today=TODAY)

    assert naive == aware
