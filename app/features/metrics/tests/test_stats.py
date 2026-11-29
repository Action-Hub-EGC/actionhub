"""Monthly query and ``GET /api/v1/datasets/<id>/stats`` (#70)."""

from datetime import datetime, timezone

import pytest
from flask_login import AnonymousUserMixin

from app import db
from app.features.dataset.services import DSDownloadRecordService
from app.features.metrics.repositories import DatasetCounterRepository
from app.features.metrics.tests.test_service import (
    add_dataset_download,
    add_dataset_view,
    make_dataset,
    make_user,
    make_workflow,
)

pytestmark = pytest.mark.integration


def _this_and_previous_month():
    """``(first day of last month, a moment this month)`` in naive UTC, as MariaDB stores them."""
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    year, month = (now.year, now.month - 1) if now.month > 1 else (now.year - 1, 12)
    return datetime(year, month, 1, 9), now.replace(day=1, hour=9, minute=0, second=0, microsecond=0)


def _key(moment):
    return f"{moment.year:04d}-{moment.month:02d}"


# ── Repository ──────────────────────────────────────────────────────────


def test_monthly_counts_groups_one_dataset_by_month(test_app, clean_database):
    with test_app.app_context():
        owner = make_user("stats-repo@example.com")
        mine = make_dataset(owner.id, "mine")
        other = make_dataset(owner.id, "other")

        add_dataset_view(mine.id, "a", datetime(2026, 1, 5, 10))
        add_dataset_view(mine.id, "b", datetime(2026, 1, 31, 23, 59))
        add_dataset_download(mine.id, "a", datetime(2026, 1, 6, 10))
        add_dataset_download(mine.id, "b", datetime(2026, 3, 1, 0, 0))
        # Another dataset and records without a dataset never count.
        add_dataset_view(other.id, "a", datetime(2026, 1, 5, 10))
        add_dataset_download(None, "orphan", datetime(2026, 1, 5, 10))
        db.session.commit()

        assert DatasetCounterRepository().monthly_counts(mine.id) == {
            (2026, 1): {"downloads": 1, "views": 2},
            (2026, 3): {"downloads": 1, "views": 0},
        }
        assert DatasetCounterRepository().monthly_counts(9999) == {}


# ── Endpoint ────────────────────────────────────────────────────────────


def test_stats_returns_totals_and_months_of_a_uvl_dataset(test_client):
    last_month, this_month = _this_and_previous_month()
    with test_client.application.app_context():
        owner = make_user("stats-uvl@example.com")
        dataset = make_dataset(owner.id, "UVL stats", doi="10.1234/stats", created_at=last_month)
        add_dataset_view(dataset.id, "a", last_month)
        add_dataset_view(dataset.id, "b", this_month)
        add_dataset_download(dataset.id, "a", last_month)
        db.session.commit()
        dataset_id = dataset.id

    response = test_client.get(f"/api/v1/datasets/{dataset_id}/stats")

    assert response.status_code == 200
    assert response.get_json() == {
        "dataset_id": dataset_id,
        "total": {"downloads": 1, "views": 2},
        "monthly": [
            {"month": _key(last_month), "downloads": 1, "views": 1},
            {"month": _key(this_month), "downloads": 0, "views": 1},
        ],
    }
    # The totals are the same counter that /api/v1/datasets/<id> shows (#69).
    assert test_client.get(f"/api/v1/datasets/{dataset_id}").get_json()["counts"] == response.get_json()["total"]


def test_stats_also_serves_workflow_datasets(test_client):
    last_month, this_month = _this_and_previous_month()
    with test_client.application.app_context():
        owner = make_user("stats-workflow@example.com")
        workflow = make_workflow(owner.id, "Workflow stats", created_at=last_month)
        add_dataset_download(workflow.id, "a", this_month)
        db.session.commit()
        workflow_id = workflow.id

    body = test_client.get(f"/api/v1/datasets/{workflow_id}/stats").get_json()

    assert body["total"] == {"downloads": 1, "views": 0}
    assert [month["month"] for month in body["monthly"]] == [_key(last_month), _key(this_month)]
    assert body["monthly"][-1]["downloads"] == 1


def test_stats_grow_after_a_new_download(test_client):
    last_month, _ = _this_and_previous_month()
    with test_client.application.app_context():
        owner = make_user("stats-grow@example.com")
        dataset_id = make_dataset(owner.id, "Growing", created_at=last_month).id

    before = test_client.get(f"/api/v1/datasets/{dataset_id}/stats").get_json()
    with test_client.application.app_context():
        DSDownloadRecordService().record_download(AnonymousUserMixin(), dataset_id, "new-browser")
    after = test_client.get(f"/api/v1/datasets/{dataset_id}/stats").get_json()

    assert before["total"]["downloads"] == 0
    assert after["total"]["downloads"] == 1
    assert after["monthly"][-1]["downloads"] == before["monthly"][-1]["downloads"] + 1


def test_stats_of_an_unknown_dataset_is_404(test_client):
    response = test_client.get("/api/v1/datasets/9999/stats")

    assert response.status_code == 404
    assert response.get_json() == {"message": "Dataset not found"}
