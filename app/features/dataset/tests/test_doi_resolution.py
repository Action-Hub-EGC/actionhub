"""Old DOIs keep working after a new version is published (#40).

``/doi/<doi>/`` resolves, in this order (``versioning-design.md`` §5.5):
``DOIMapping`` (redirect), the DOI of a version, the concept DOI, the
``dataset_doi`` of a dataset without versions, and otherwise 404.
"""

from contextlib import contextmanager
from datetime import datetime
from types import SimpleNamespace

import pytest
from flask import template_rendered

from app import db
from app.features.auth.repositories import UserRepository
from app.features.dataset.models import BaseDataset, DataSet, DatasetVersion, DSMetaData, PublicationType
from app.features.dataset.repositories import DOIMappingRepository
from app.features.dataset.services import DOIResolutionService
from app.features.dataset.tests.test_new_version import VersionedFakenodoRequests
from app.features.dataset.versioning import NewVersionService
from app.features.workflow.lifecycle import WorkflowPublicationService
from app.features.workflow.services import WorkflowDatasetService
from app.features.workflow.tests.test_package import MANIFEST, WORKFLOW, make_zip
from fakenodo.app import create_app as create_fakenodo
from fakenodo.store import DepositionStore

pytestmark = pytest.mark.integration

CONCEPT_DOI = "10.5072/fakenodo.1"
V1_DOI = "10.5072/fakenodo.2"
V2_DOI = "10.5072/fakenodo.3"


def _owner(email="owner@example.com"):
    return UserRepository().create(email=email, password="secret")


def _versioned_dataset(owner, dois=(V1_DOI, V2_DOI), concept_doi=CONCEPT_DOI, draft=False, title="Versioned"):
    """A dataset whose versions 1..n are published with *dois*, plus an optional open draft."""
    meta = DSMetaData(
        title=title,
        description="desc",
        publication_type=PublicationType.NONE,
        dataset_doi=dois[-1] if dois else None,
        concept_doi=concept_doi,
    )
    db.session.add(meta)
    db.session.flush()
    dataset = DataSet(user_id=owner.id, ds_meta_data_id=meta.id)
    db.session.add(dataset)
    db.session.flush()
    for number, doi in enumerate(dois, start=1):
        db.session.add(DatasetVersion(dataset_id=dataset.id, number=number, doi=doi, published_at=datetime.utcnow()))
    if draft:
        db.session.add(DatasetVersion(dataset_id=dataset.id, number=len(dois) + 1))
    db.session.commit()
    return dataset


@contextmanager
def rendered_versions(app):
    """Record, for each page rendered, the version number it got and whether it came from the concept DOI."""
    recorded = []

    def record(sender, template, context, **extra):
        if template.name == "dataset/view_dataset.html":
            version = context.get("dataset_version")
            recorded.append((version.number if version else None, context.get("is_concept_doi")))

    template_rendered.connect(record, app)
    try:
        yield recorded
    finally:
        template_rendered.disconnect(record, app)


# ── Service ─────────────────────────────────────────────────────────────


def test_each_version_doi_resolves_to_its_own_version(test_app, clean_database):
    with test_app.app_context():
        dataset = _versioned_dataset(_owner())
        service = DOIResolutionService()

        first, second = service.resolve(V1_DOI), service.resolve(V2_DOI)

        assert first.dataset.id == second.dataset.id == dataset.id
        assert (first.version.number, first.version.doi, first.is_concept) == (1, V1_DOI, False)
        assert (second.version.number, second.version.doi, second.is_concept) == (2, V2_DOI, False)


def test_the_concept_doi_resolves_to_the_latest_published_version(test_app, clean_database):
    with test_app.app_context():
        dataset = _versioned_dataset(_owner(), draft=True)

        resolved = DOIResolutionService().resolve(CONCEPT_DOI)

        # The open draft (v3) has no DOI yet, so the concept DOI stays on v2.
        assert resolved.dataset.id == dataset.id
        assert (resolved.version.number, resolved.is_concept) == (2, True)


def test_a_dataset_without_versions_still_resolves_by_its_dataset_doi(test_app, clean_database):
    with test_app.app_context():
        dataset = _versioned_dataset(_owner(), dois=(), concept_doi=None)
        dataset.ds_meta_data.dataset_doi = "10.1234/legacy"
        db.session.commit()

        resolved = DOIResolutionService().resolve("10.1234/legacy")

        assert resolved.dataset.id == dataset.id
        assert (resolved.version, resolved.is_concept) == (None, False)


def test_unknown_or_empty_dois_resolve_to_nothing(test_app, clean_database):
    with test_app.app_context():
        _versioned_dataset(_owner(), draft=True)
        service = DOIResolutionService()

        assert service.resolve("10.5072/fakenodo.999") is None
        assert service.resolve("") is None
        assert service.resolve(None) is None


def test_dois_of_different_datasets_do_not_mix(test_app, clean_database):
    with test_app.app_context():
        owner = _owner()
        first = _versioned_dataset(owner, title="First")
        second = _versioned_dataset(
            owner, dois=("10.5072/fakenodo.12",), concept_doi="10.5072/fakenodo.11", title="Second"
        )
        service = DOIResolutionService()

        assert service.resolve(V1_DOI).dataset.id == first.id
        assert service.resolve("10.5072/fakenodo.11").dataset.id == second.id
        assert service.resolve("10.5072/fakenodo.12").version.dataset_id == second.id


# ── /doi/<doi>/ and the badge ───────────────────────────────────────────


def test_old_new_and_concept_dois_open_the_dataset_page(test_client):
    with test_client.application.app_context():
        _versioned_dataset(_owner(), title="Versioned page")

    with rendered_versions(test_client.application) as rendered:
        responses = [test_client.get(f"/doi/{doi}/") for doi in (V1_DOI, V2_DOI, CONCEPT_DOI)]

    assert [response.status_code for response in responses] == [200, 200, 200]
    assert all("Versioned page" in response.get_data(as_text=True) for response in responses)
    assert rendered == [(1, False), (2, False), (2, True)]


def test_unknown_doi_returns_a_404_that_names_the_doi(test_client):
    with test_client.application.app_context():
        _versioned_dataset(_owner())

    response = test_client.get("/doi/10.5072/fakenodo.999/")

    assert response.status_code == 404
    assert "No dataset has the DOI 10.5072/fakenodo.999." in response.get_data(as_text=True)


def test_doi_mapping_still_takes_precedence(test_client):
    with test_client.application.app_context():
        _versioned_dataset(_owner())
        DOIMappingRepository().create(dataset_doi_old=V1_DOI, dataset_doi_new=V2_DOI)

    response = test_client.get(f"/doi/{V1_DOI}/", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(f"/doi/{V2_DOI}/")


def test_the_badge_of_an_old_or_concept_doi_keeps_working(test_client):
    with test_client.application.app_context():
        _versioned_dataset(_owner(), title="Badged")

    for doi in (V1_DOI, V2_DOI, CONCEPT_DOI):
        response = test_client.get(f"/doi/{doi}/badge.svg")
        assert response.status_code == 200
        assert response.mimetype == "image/svg+xml"
    assert test_client.get("/doi/10.5072/fakenodo.999/badge.svg").status_code == 404


# ── End to end against fakenodo ─────────────────────────────────────────


@pytest.fixture
def fakenodo(tmp_path, monkeypatch):
    app = create_fakenodo(DepositionStore(tmp_path / "fakenodo.sqlite3"))
    app.config["TESTING"] = True
    monkeypatch.setenv("ZENODO_API_URL", "http://fakenodo:8000/api/deposit/depositions")
    monkeypatch.setattr("app.features.zenodo.services.requests", VersionedFakenodoRequests(app.test_client()))
    return app.extensions["fakenodo_store"]


@pytest.fixture
def uploads(tmp_path, monkeypatch):
    monkeypatch.setenv("WORKING_DIR", str(tmp_path))
    return tmp_path


def test_publishing_v2_keeps_the_v1_doi_working(test_client, uploads, fakenodo):
    app = test_client.application
    with app.app_context():
        owner = _owner("wf-doi@example.com")
        package = SimpleNamespace(read=lambda: make_zip({}))
        workflow, issues = WorkflowDatasetService().upload_package(package, owner)
        assert issues == []
        v1_doi = WorkflowPublicationService().publish(workflow)

        service = NewVersionService()
        draft = service.start(workflow)
        service.replace_file(draft, "workflow.yml", WORKFLOW.replace("@v4", "@v5").encode())
        service.replace_file(draft, "actionhub.yaml", MANIFEST.replace("1.0.0", "2.0.0").encode())
        v2_doi = service.publish(draft)

        workflow = db.session.get(BaseDataset, workflow.id)
        concept_doi = workflow.ds_meta_data.concept_doi
        # Publishing v2 moved dataset_doi, which is what /doi/<v1>/ used to look up.
        assert workflow.ds_meta_data.dataset_doi == v2_doi != v1_doi
        assert concept_doi not in (None, v1_doi, v2_doi)

    with rendered_versions(app) as rendered:
        statuses = [test_client.get(f"/doi/{doi}/").status_code for doi in (v1_doi, v2_doi, concept_doi)]

    assert statuses == [200, 200, 200]
    assert rendered == [(1, False), (2, False), (2, True)]
