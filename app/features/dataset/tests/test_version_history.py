"""Version history and older-version warning (#42/#43)."""

from datetime import datetime

import pytest
from bs4 import BeautifulSoup

from app import db
from app.features.auth.repositories import UserRepository
from app.features.dataset.models import DataSet, DatasetVersion, DSMetaData, PublicationType
from app.features.workflow.models import WorkflowDataset, WorkflowVersion
from app.features.workflow.security import L4SecurityEvaluator

pytestmark = pytest.mark.integration

WORKFLOW = """name: demo
on: push
permissions: read-all
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@0123456789abcdef0123456789abcdef01234567
"""


def _owner(email):
    return UserRepository().create(email=email, password="secret")


def _versioned_dataset(owner, dois=("10.1234/v1", "10.1234/v2"), notes=(None, "Second release")):
    meta = DSMetaData(
        title="Versioned dataset",
        description="Version history",
        publication_type=PublicationType.NONE,
        dataset_doi=dois[-1],
        concept_doi="10.1234/concept",
    )
    db.session.add(meta)
    db.session.flush()
    dataset = DataSet(user_id=owner.id, ds_meta_data_id=meta.id)
    db.session.add(dataset)
    db.session.flush()
    for number, (doi, note) in enumerate(zip(dois, notes), start=1):
        db.session.add(
            DatasetVersion(
                dataset_id=dataset.id,
                number=number,
                doi=doi,
                change_note=note,
                created_at=datetime(2024, 1, number),
                published_at=datetime(2024, 1, number, 12),
            )
        )
    db.session.commit()
    return dataset


def _page(client, doi):
    response = client.get(f"/doi/{doi}/")
    assert response.status_code == 200
    return BeautifulSoup(response.get_data(as_text=True), "html.parser")


def test_published_versions_are_newest_first_and_skip_drafts(test_app, clean_database):
    with test_app.app_context():
        dataset = _versioned_dataset(_owner("history-order@example.com"))
        dataset.dataset_versions.append(DatasetVersion(dataset_id=dataset.id, number=3, change_note="Draft"))
        db.session.commit()

        assert [version.number for version in dataset.published_dataset_versions()] == [2, 1]
        assert dataset.latest_published_dataset_version().number == 2


def test_version_history_shows_latest_badge_and_all_published_versions(test_client):
    with test_client.application.app_context():
        _versioned_dataset(_owner("history-page@example.com"))

    soup = _page(test_client, "10.1234/v2")
    history = soup.find(id="version-history")
    entries = history.select('.list-group-item[id^="version-"]')

    assert [entry["id"] for entry in entries] == ["version-2", "version-1"]
    assert "Version 2" in history.get_text()
    assert "Version 1" in history.get_text()
    assert "Second release" in history.get_text()
    assert history.find(id="latest-version-badge") is not None
    assert len(history.find_all(id="latest-version-badge")) == 1


def test_workflow_history_shows_the_grade_of_each_version(test_app, test_client, clean_database):
    with test_app.app_context():
        owner = _owner("history-workflow@example.com")
        meta = DSMetaData(
            title="Workflow history",
            description="Workflow versions",
            publication_type=PublicationType.NONE,
            dataset_doi="10.1234/wf-v2",
            concept_doi="10.1234/wf-concept",
        )
        db.session.add(meta)
        db.session.flush()
        workflow = WorkflowDataset(
            user_id=owner.id,
            ds_meta_data_id=meta.id,
            manifest_json="{}",
            validation_status="published",
        )
        db.session.add(workflow)
        db.session.flush()
        for number in (1, 2):
            version = DatasetVersion(
                dataset_id=workflow.id,
                number=number,
                doi=f"10.1234/wf-v{number}",
                published_at=datetime(2024, 2, number),
            )
            db.session.add(version)
            db.session.flush()
            db.session.add(
                WorkflowVersion(
                    workflow_dataset_id=workflow.id,
                    dataset_version_id=version.id,
                    manifest_json="{}",
                    workflow_yaml=WORKFLOW,
                )
            )
        db.session.commit()
        expected_grade = L4SecurityEvaluator().evaluate_text(WORKFLOW).grade

    soup = _page(test_client, "10.1234/wf-v1")
    history = soup.find(id="version-history")
    grades = [badge.get_text(strip=True) for badge in history.find_all("span", class_="badge bg-dark")]

    assert grades == [f"Grade {expected_grade}", f"Grade {expected_grade}"]
