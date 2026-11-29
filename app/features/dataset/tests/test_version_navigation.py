"""End-to-end tests for WI-197: version list, DOI resolution and old version downloads (#47)."""

import io
import os
import zipfile
from datetime import datetime
from types import SimpleNamespace

import pytest
from bs4 import BeautifulSoup

from app import db
from app.features.auth.repositories import UserRepository
from app.features.dataset.models import (
    BaseDataset,
    DataSet,
    DatasetVersion,
    DSMetaData,
    PublicationType,
)
from app.features.dataset.repositories import DOIMappingRepository
from app.features.dataset.tests.test_new_version import VersionedFakenodoRequests
from app.features.dataset.versioning import NewVersionService
from app.features.featuremodel.models import FeatureModel, FMMetaData
from app.features.hubfile.models import Hubfile
from app.features.hubfile.services import HubfileService
from app.features.metrics.services import DatasetCounterService
from app.features.workflow.lifecycle import WorkflowPublicationService
from app.features.workflow.models import WorkflowDataset
from app.features.workflow.services import WorkflowDatasetService
from app.features.workflow.tests.test_package import MANIFEST, make_zip
from fakenodo.app import create_app as create_fakenodo
from fakenodo.store import DepositionStore

pytestmark = pytest.mark.integration

INSECURE_WORKFLOW = """name: Insecure CI
on: push
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - uses: actions/cache@v4
"""

HARDENED_WORKFLOW = """name: Hardened CI
on: push
permissions: read-all
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@0123456789abcdef0123456789abcdef01234567
"""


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


def _zip_contents(data: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return {info.filename: archive.read(info) for info in archive.infolist() if not info.is_dir()}


def _soup(client, url):
    response = client.get(url)
    assert response.status_code == 200
    return BeautifulSoup(response.get_data(as_text=True), "html.parser")


def _create_three_version_uvl(email="nav-uvl@example.com"):
    owner = UserRepository().create(email=email, password="secret")
    meta = DSMetaData(
        title="Three-version UVL",
        description="UVL dataset with three published versions and an open draft",
        publication_type=PublicationType.NONE,
        dataset_doi="10.5072/nav-uvl.v3",
        concept_doi="10.5072/nav-uvl.concept",
    )
    db.session.add(meta)
    db.session.flush()
    dataset = DataSet(user_id=owner.id, ds_meta_data_id=meta.id)
    db.session.add(dataset)
    db.session.flush()

    hubfiles = HubfileService()
    file_ids = {}
    specs = [
        (1, "10.5072/nav-uvl.v1", "v1.uvl", b"features\n    RootV1\n", "Initial UVL"),
        (2, "10.5072/nav-uvl.v2", "v2.uvl", b"features\n    RootV2\n", "Second UVL"),
        (3, "10.5072/nav-uvl.v3", "v3.uvl", b"features\n    RootV3\n", "Third UVL"),
        (4, None, "v4_draft.uvl", b"features\n    DraftV4\n", "Open draft"),
    ]
    for number, doi, filename, content, note in specs:
        version = DatasetVersion(
            dataset_id=dataset.id,
            number=number,
            doi=doi,
            change_note=note,
            created_at=datetime(2024, 1, number),
            published_at=datetime(2024, 1, number, 12) if doi else None,
        )
        db.session.add(version)
        db.session.flush()

        fm_meta = FMMetaData(
            uvl_filename=filename,
            title=f"UVL v{number}",
            description=f"Version {number}",
            publication_type=PublicationType.NONE,
        )
        db.session.add(fm_meta)
        db.session.flush()

        fm = FeatureModel(data_set_id=dataset.id, dataset_version_id=version.id, fm_meta_data_id=fm_meta.id)
        db.session.add(fm)
        db.session.flush()

        version_dir = hubfiles.version_directory(dataset, version)
        os.makedirs(version_dir, exist_ok=True)
        with open(os.path.join(version_dir, filename), "wb") as handle:
            handle.write(content)

        hubfile = Hubfile(name=filename, checksum=f"nav-sum-{number}", size=len(content), feature_model_id=fm.id)
        db.session.add(hubfile)
        db.session.flush()
        file_ids[number] = hubfile.id

    db.session.commit()
    return dataset.id, file_ids


def test_uvl_three_version_navigation_history_dois_and_downloads(test_client, uploads):
    with test_client.application.app_context():
        dataset_id, file_ids = _create_three_version_uvl()

    # Check history order (3 -> 2 -> 1), draft exclusion, warnings, and DOIs on every entry point.
    for url, expected_version, expect_warning, expect_concept_note in (
        ("/doi/10.5072/nav-uvl.v1/", 1, True, False),
        ("/doi/10.5072/nav-uvl.v2/", 2, True, False),
        ("/doi/10.5072/nav-uvl.v3/", 3, False, False),
        ("/doi/10.5072/nav-uvl.concept/", 3, False, True),
    ):
        soup = _soup(test_client, url)
        history = soup.find(id="version-history")
        entries = history.select('.list-group-item[id^="version-"]')
        assert [entry["id"] for entry in entries] == ["version-3", "version-2", "version-1"]
        assert len(history.find_all(id="latest-version-badge")) == 1
        assert history.find(id="latest-version-badge").parent.find("strong").get_text() == "Version 3"
        assert "v4_draft.uvl" not in soup.get_text()

        warning = soup.find(id="older-version-warning")
        if expect_warning:
            assert warning is not None
            assert f"version {expected_version}" in warning.get_text()
            assert warning.find("a")["href"].endswith("/doi/10.5072/nav-uvl.v3/")
        else:
            assert warning is None

        assert f"10.5072/nav-uvl.v{expected_version}" in soup.find(id="version-doi-section").get_text()
        assert "10.5072/nav-uvl.concept" in soup.find(id="concept-doi-section").get_text()
        assert soup.find(id="doi-citation-help") is not None
        assert (soup.find(id="concept-doi-resolved-note") is not None) is expect_concept_note

        page_text = soup.get_text()
        assert f"v{expected_version}.uvl" in page_text

    # Downloading older versions (v1, v2) and an individual v1 file returns exact bytes and keeps downloads at 0.
    v1_zip = test_client.get(f"/dataset/download/{dataset_id}/v/1")
    v2_zip = test_client.get(f"/dataset/download/{dataset_id}/v/2")
    v1_single = test_client.get(f"/file/download/{file_ids[1]}")

    assert v1_zip.status_code == 200
    assert _zip_contents(v1_zip.data) == {f"dataset_{dataset_id}/v1.uvl": b"features\n    RootV1\n"}
    assert v2_zip.status_code == 200
    assert _zip_contents(v2_zip.data) == {f"dataset_{dataset_id}/v2.uvl": b"features\n    RootV2\n"}
    assert v1_single.status_code == 200
    assert v1_single.data == b"features\n    RootV1\n"

    assert test_client.get(f"/api/v1/datasets/{dataset_id}").get_json()["counts"]["downloads"] == 0
    assert test_client.get(f"/api/v1/datasets/{dataset_id}/stats").get_json()["total"]["downloads"] == 0

    # Downloading the latest version returns v3 and increments the counter to 1 everywhere.
    v3_zip = test_client.get(f"/dataset/download/{dataset_id}")
    assert v3_zip.status_code == 200
    assert _zip_contents(v3_zip.data) == {f"dataset_{dataset_id}/v3.uvl": b"features\n    RootV3\n"}
    assert test_client.get(f"/api/v1/datasets/{dataset_id}").get_json()["counts"]["downloads"] == 1
    assert test_client.get(f"/api/v1/datasets/{dataset_id}/stats").get_json()["total"]["downloads"] == 1

    badge = test_client.get("/doi/10.5072/nav-uvl.v3/badge.svg")
    assert badge.status_code == 200
    assert "1 download" in badge.get_data(as_text=True)

    # Draft v4 cannot be downloaded via explicit version route.
    assert test_client.get(f"/dataset/download/{dataset_id}/v/4").status_code == 404


def test_workflow_multi_version_history_grades_warnings_dois_and_downloads(test_client, uploads, fakenodo):
    with test_client.application.app_context():
        owner = UserRepository().create(email="nav-wf@example.com", password="secret")
        package = SimpleNamespace(
            read=lambda: make_zip({"workflow.yml": INSECURE_WORKFLOW, "fixtures/legacy.txt": "v1\n"})
        )
        workflow, issues = WorkflowDatasetService().upload_package(package, owner)
        assert issues == []
        v1_doi = WorkflowPublicationService().publish(workflow)

        versioning = NewVersionService()
        draft_v2 = versioning.start(workflow)
        draft_v2.change_note = "Harden permissions and pin actions"
        versioning.replace_file(draft_v2, "workflow.yml", HARDENED_WORKFLOW.encode())
        versioning.replace_file(draft_v2, "actionhub.yaml", MANIFEST.replace("1.0.0", "2.0.0").encode())
        versioning.remove_file(draft_v2, "fixtures/legacy.txt")
        versioning.add_file(draft_v2, "fixtures/hardened.txt", b"v2\n")
        v2_doi = versioning.publish(draft_v2)

        # Open an unpublished v3 draft that must remain hidden.
        draft_v3 = versioning.start(db.session.get(BaseDataset, workflow.id))
        versioning.add_file(draft_v3, "fixtures/draft.txt", b"v3\n")

        workflow = db.session.get(BaseDataset, workflow.id)
        workflow_id = workflow.id
        concept_doi = workflow.ds_meta_data.concept_doi
        assert workflow.grade == "A"

    # Opening v1 shows distinct grades per version (A on v2, F on v1), security warning, older warning, and v1 DOI.
    v1_soup = _soup(test_client, f"/doi/{v1_doi}/")
    history = v1_soup.find(id="version-history")
    assert [e["id"] for e in history.select('.list-group-item[id^="version-"]')] == ["version-2", "version-1"]
    assert history.find(id="grade-version-2").get_text(strip=True) == "Grade A"
    assert history.find(id="grade-version-1").get_text(strip=True) == "Grade F"
    assert "Harden permissions and pin actions" in history.get_text()
    assert v1_soup.find(id="older-version-warning") is not None
    assert "Advertencia de seguridad" in v1_soup.get_text()
    assert v1_doi in v1_soup.find(id="version-doi-section").get_text()
    assert concept_doi in v1_soup.find(id="concept-doi-section").get_text()
    assert v1_soup.find(id="download-dataset-button")["href"] == f"/workflow/{workflow_id}/v/1/download"

    # Opening v2 and Concept DOI shows Grade A without security warning or older-version banner.
    for url, expect_concept_note in ((f"/doi/{v2_doi}/", False), (f"/doi/{concept_doi}/", True)):
        soup = _soup(test_client, url)
        assert soup.find(id="older-version-warning") is None
        assert "Advertencia de seguridad" not in soup.get_text()
        assert v2_doi in soup.find(id="version-doi-section").get_text()
        assert (soup.find(id="concept-doi-resolved-note") is not None) is expect_concept_note
        assert soup.find(id="download-dataset-button")["href"] == f"/workflow/{workflow_id}/download"

    # Downloading v1 returns exact v1 files and leaves download counters at 0.
    v1_zip = test_client.get(f"/workflow/{workflow_id}/v/1/download")
    assert v1_zip.status_code == 200
    assert "demo-workflow-1.0.0.zip" in v1_zip.headers["Content-Disposition"]
    v1_files = _zip_contents(v1_zip.data)
    assert "fixtures/legacy.txt" in v1_files
    assert "fixtures/hardened.txt" not in v1_files
    assert b"actions/checkout@v4" in v1_files["workflow.yml"]
    assert test_client.get(f"/api/v1/datasets/{workflow_id}/stats").get_json()["total"]["downloads"] == 0

    # Downloading latest (v2) returns v2 files and increments the counter to 1.
    v2_zip = test_client.get(f"/workflow/{workflow_id}/download")
    assert v2_zip.status_code == 200
    assert "demo-workflow-2.0.0.zip" in v2_zip.headers["Content-Disposition"]
    v2_files = _zip_contents(v2_zip.data)
    assert "fixtures/hardened.txt" in v2_files
    assert "fixtures/legacy.txt" not in v2_files
    assert b"permissions: read-all" in v2_files["workflow.yml"]
    assert test_client.get(f"/api/v1/datasets/{workflow_id}/stats").get_json()["total"]["downloads"] == 1
    with test_client.application.app_context():
        assert DatasetCounterService().counts(workflow_id)["downloads"] == 1

    # Draft v3 cannot be downloaded.
    assert test_client.get(f"/workflow/{workflow_id}/v/3/download").status_code == 404


def test_doi_mapping_redirect_coexists_with_version_history_and_concept_doi(test_client, uploads):
    with test_client.application.app_context():
        _create_three_version_uvl("nav-mapping@example.com")
        DOIMappingRepository().create(dataset_doi_old="10.5072/retired.1", dataset_doi_new="10.5072/nav-uvl.v3")

    redirect_resp = test_client.get("/doi/10.5072/retired.1/", follow_redirects=False)
    assert redirect_resp.status_code == 302
    assert redirect_resp.headers["Location"].endswith("/doi/10.5072/nav-uvl.v3/")

    followed = test_client.get("/doi/10.5072/retired.1/", follow_redirects=True)
    assert followed.status_code == 200
    soup = BeautifulSoup(followed.get_data(as_text=True), "html.parser")
    assert soup.find(id="older-version-warning") is None
    assert soup.find(id="version-history") is not None
    assert "10.5072/nav-uvl.v3" in soup.find(id="version-doi-section").get_text()
    assert "10.5072/nav-uvl.concept" in soup.find(id="concept-doi-section").get_text()

    unknown = test_client.get("/doi/10.5072/nonexistent.999/")
    assert unknown.status_code == 404
    assert "10.5072/nonexistent.999" in unknown.get_data(as_text=True)


def test_legacy_uvl_v1_without_version_fk_and_workflow_without_workflow_version(test_client, uploads):
    with test_client.application.app_context():
        owner = UserRepository().create(email="nav-legacy@example.com", password="secret")

        uvl_meta = DSMetaData(
            title="Legacy UVL",
            description="Pre-#37 UVL dataset",
            publication_type=PublicationType.NONE,
            dataset_doi="10.5072/legacy-uvl.v1",
        )
        db.session.add(uvl_meta)
        db.session.flush()
        uvl = DataSet(user_id=owner.id, ds_meta_data_id=uvl_meta.id)
        db.session.add(uvl)
        db.session.flush()
        uvl_v1 = DatasetVersion(
            dataset_id=uvl.id,
            number=1,
            doi="10.5072/legacy-uvl.v1",
            created_at=datetime(2024, 1, 1),
            published_at=datetime(2024, 1, 1, 12),
        )
        db.session.add(uvl_v1)
        db.session.flush()
        fm_meta = FMMetaData(
            uvl_filename="legacy.uvl",
            title="Legacy model",
            description="No dataset_version_id",
            publication_type=PublicationType.NONE,
        )
        db.session.add(fm_meta)
        db.session.flush()
        fm = FeatureModel(data_set_id=uvl.id, dataset_version_id=None, fm_meta_data_id=fm_meta.id)
        db.session.add(fm)
        db.session.flush()
        content = b"features\n    LegacyRoot\n"
        db.session.add(Hubfile(name="legacy.uvl", checksum="legacy-sum", size=len(content), feature_model_id=fm.id))
        db.session.flush()

        assert uvl.get_files_count(uvl_v1) == 1
        assert uvl.get_file_total_size(uvl_v1) == len(content)

        wf_meta = DSMetaData(
            title="Legacy Workflow",
            description="Pre-#36 workflow version",
            publication_type=PublicationType.NONE,
            dataset_doi="10.5072/legacy-wf.v2",
        )
        db.session.add(wf_meta)
        db.session.flush()
        workflow = WorkflowDataset(
            user_id=owner.id,
            ds_meta_data_id=wf_meta.id,
            manifest_json="{}",
            validation_status="published",
        )
        db.session.add(workflow)
        db.session.flush()
        db.session.add(
            DatasetVersion(
                dataset_id=workflow.id,
                number=1,
                doi="10.5072/legacy-wf.v1",
                created_at=datetime(2024, 1, 1),
                published_at=datetime(2024, 1, 1, 12),
            )
        )
        db.session.commit()
        workflow_id = workflow.id

    uvl_page = _soup(test_client, "/doi/10.5072/legacy-uvl.v1/")
    assert "legacy.uvl" in uvl_page.get_text()
    assert f"{len(content)} bytes" in uvl_page.find(id="download-dataset-button").get_text()
    assert test_client.get(f"/workflow/{workflow_id}/v/1/download").status_code == 404
