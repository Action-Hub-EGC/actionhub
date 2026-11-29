"""Concept DOI vs. version DOI display and resolution (#45)."""

from datetime import datetime
from types import SimpleNamespace

import pytest
from bs4 import BeautifulSoup

from app import db
from app.features.auth.repositories import UserRepository
from app.features.dataset.models import BaseDataset, DataSet, DatasetVersion, DSMetaData, PublicationType
from app.features.dataset.tests.test_new_version import VersionedFakenodoRequests
from app.features.dataset.versioning import NewVersionService
from app.features.workflow.lifecycle import WorkflowPublicationService
from app.features.workflow.services import WorkflowDatasetService
from app.features.workflow.tests.test_package import MANIFEST, WORKFLOW, make_zip
from fakenodo.app import create_app as create_fakenodo
from fakenodo.store import DepositionStore

pytestmark = pytest.mark.integration

CONCEPT_DOI = "10.5072/concept.100"
V1_DOI = "10.5072/version.101"
V2_DOI = "10.5072/version.102"


@pytest.fixture
def uploads(tmp_path, monkeypatch):
    monkeypatch.setenv("WORKING_DIR", str(tmp_path))
    return tmp_path


@pytest.fixture
def fakenodo(tmp_path, monkeypatch):
    app = create_fakenodo(DepositionStore(tmp_path / "fakenodo.sqlite3"))
    app.config["TESTING"] = True
    monkeypatch.setenv("ZENODO_API_URL", "http://fakenodo:8000/api/deposit/depositions")
    monkeypatch.setattr("app.features.zenodo.services.requests", VersionedFakenodoRequests(app.test_client()))
    return app.extensions["fakenodo_store"]


def _owner(email):
    return UserRepository().create(email=email, password="secret")


def _versioned_uvl(email, dois=(V1_DOI, V2_DOI), concept_doi=CONCEPT_DOI, draft=False):
    owner = _owner(email)
    meta = DSMetaData(
        title="Concept vs Version UVL",
        description="Dataset testing concept and version DOIs",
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
        db.session.add(
            DatasetVersion(
                dataset_id=dataset.id,
                number=number,
                doi=doi,
                created_at=datetime(2024, 1, number),
                published_at=datetime(2024, 1, number, 12),
            )
        )
    if draft:
        db.session.add(DatasetVersion(dataset_id=dataset.id, number=len(dois) + 1))
    db.session.commit()
    return dataset


def _soup(client, url):
    response = client.get(url)
    assert response.status_code == 200
    return BeautifulSoup(response.get_data(as_text=True), "html.parser")


def test_version_and_concept_dois_resolve_and_explain_their_difference_for_uvl(test_client):
    with test_client.application.app_context():
        _versioned_uvl("concept-uvl@example.com")

    # Opening v1 shows v1's specific DOI plus the shared Concept DOI and explanation.
    v1_soup = _soup(test_client, f"/doi/{V1_DOI}/")
    assert V1_DOI in v1_soup.find(id="version-doi-section").get_text()
    assert V2_DOI not in v1_soup.find(id="version-doi-section").get_text()
    assert CONCEPT_DOI in v1_soup.find(id="concept-doi-section").get_text()
    assert v1_soup.find(id="concept-doi-link")["href"].endswith(f"/doi/{CONCEPT_DOI}/")
    assert v1_soup.find(id="concept-doi-resolved-note") is None
    help_text = v1_soup.find(id="doi-citation-help").get_text()
    assert "Version DOI" in help_text
    assert "Concept DOI" in help_text
    assert "latest published version" in help_text

    # Opening v2 shows v2's specific DOI.
    v2_soup = _soup(test_client, f"/doi/{V2_DOI}/")
    assert V2_DOI in v2_soup.find(id="version-doi-section").get_text()
    assert v2_soup.find(id="concept-doi-resolved-note") is None

    # Opening the Concept DOI resolves to the latest version (v2) and states it explicitly.
    concept_soup = _soup(test_client, f"/doi/{CONCEPT_DOI}/")
    assert V2_DOI in concept_soup.find(id="version-doi-section").get_text()
    assert CONCEPT_DOI in concept_soup.find(id="concept-doi-section").get_text()
    note = concept_soup.find(id="concept-doi-resolved-note")
    assert note is not None
    assert "version 2" in note.get_text()


def test_concept_doi_follows_latest_published_version_while_version_doi_stays_fixed(test_client):
    with test_client.application.app_context():
        dataset = _versioned_uvl(
            "concept-evolve@example.com",
            dois=("10.5072/evolve.v1",),
            concept_doi="10.5072/evolve.concept",
            draft=True,
        )
        dataset_id = dataset.id

    # While v2 is still an unpublished draft, Concept DOI stays on v1.
    before = _soup(test_client, "/doi/10.5072/evolve.concept/")
    assert "10.5072/evolve.v1" in before.find(id="version-doi-section").get_text()
    assert "version 1" in before.find(id="concept-doi-resolved-note").get_text()

    # Once v2 is published, Concept DOI resolves to v2 while v1's DOI stays on v1.
    with test_client.application.app_context():
        dataset = db.session.get(BaseDataset, dataset_id)
        draft_v2 = dataset.latest_dataset_version()
        draft_v2.doi = "10.5072/evolve.v2"
        draft_v2.published_at = datetime(2024, 2, 1, 12)
        dataset.ds_meta_data.dataset_doi = "10.5072/evolve.v2"
        db.session.commit()

    after_concept = _soup(test_client, "/doi/10.5072/evolve.concept/")
    assert "10.5072/evolve.v2" in after_concept.find(id="version-doi-section").get_text()
    assert "version 2" in after_concept.find(id="concept-doi-resolved-note").get_text()

    after_v1 = _soup(test_client, "/doi/10.5072/evolve.v1/")
    assert "10.5072/evolve.v1" in after_v1.find(id="version-doi-section").get_text()
    assert "10.5072/evolve.concept" in after_v1.find(id="concept-doi-section").get_text()


def test_workflow_concept_and_version_dois_resolve_and_appear_on_both_pages(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        owner = _owner("concept-wf@example.com")
        package = SimpleNamespace(read=lambda: make_zip({}))
        workflow, issues = WorkflowDatasetService().upload_package(package, owner)
        assert issues == []
        v1_doi = WorkflowPublicationService().publish(workflow)

        versioning = NewVersionService()
        draft = versioning.start(workflow)
        versioning.replace_file(draft, "workflow.yml", WORKFLOW.replace("@v4", "@v5").encode())
        versioning.replace_file(draft, "actionhub.yaml", MANIFEST.replace("1.0.0", "2.0.0").encode())
        v2_doi = versioning.publish(draft)

        workflow = db.session.get(BaseDataset, workflow.id)
        workflow_id = workflow.id
        concept_doi = workflow.ds_meta_data.concept_doi
        assert concept_doi not in (None, v1_doi, v2_doi)

    v1_soup = _soup(test_client, f"/doi/{v1_doi}/")
    assert v1_doi in v1_soup.find(id="version-doi-section").get_text()
    assert concept_doi in v1_soup.find(id="concept-doi-section").get_text()
    assert v1_soup.find(id="doi-citation-help") is not None

    concept_soup = _soup(test_client, f"/doi/{concept_doi}/")
    assert v2_doi in concept_soup.find(id="version-doi-section").get_text()
    assert "version 2" in concept_soup.find(id="concept-doi-resolved-note").get_text()

    detail_soup = _soup(test_client, f"/workflow/{workflow_id}")
    concept_dd = detail_soup.find(id="workflow-concept-doi")
    assert concept_dd is not None
    assert concept_doi in concept_dd.get_text()
    assert concept_dd.find("a")["href"].endswith(f"/doi/{concept_doi}/")


def test_dataset_without_concept_doi_still_shows_version_doi_and_citation_help(test_client):
    with test_client.application.app_context():
        _versioned_uvl("no-concept@example.com", dois=("10.1234/only-version",), concept_doi=None)

    soup = _soup(test_client, "/doi/10.1234/only-version/")
    assert "10.1234/only-version" in soup.find(id="version-doi-section").get_text()
    assert soup.find(id="concept-doi-section") is None
    assert soup.find(id="doi-citation-help") is not None


def test_doi_url_helpers_use_configured_scheme_and_domain(test_app, clean_database, monkeypatch):
    monkeypatch.setitem(test_app.config, "PREFERRED_URL_SCHEME", "https")
    monkeypatch.setitem(test_app.config, "DOMAIN", "actionhub.example.org")
    with test_app.app_context():
        with_concept = _versioned_uvl("urls-with@example.com")
        without_concept = _versioned_uvl("urls-without@example.com", dois=("10.1234/single",), concept_doi=None)

        assert with_concept.get_doi_url(V1_DOI) == f"https://actionhub.example.org/doi/{V1_DOI}"
        assert with_concept.get_concept_doi_url() == f"https://actionhub.example.org/doi/{CONCEPT_DOI}"
        assert without_concept.get_concept_doi_url() is None
