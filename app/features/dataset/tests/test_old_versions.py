"""Open and download previous dataset versions without counting them as latest (#44)."""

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
    DSDownloadRecord,
    DSMetaData,
    PublicationType,
)
from app.features.dataset.tests.test_new_version import VersionedFakenodoRequests
from app.features.dataset.versioning import NewVersionService
from app.features.featuremodel.models import FeatureModel, FMMetaData
from app.features.hubfile.models import Hubfile
from app.features.hubfile.services import HubfileService
from app.features.metrics.services import DatasetCounterService
from app.features.workflow.lifecycle import WorkflowPublicationService
from app.features.workflow.services import WorkflowDatasetService
from app.features.workflow.tests.test_package import MANIFEST, WORKFLOW, make_zip
from fakenodo.app import create_app as create_fakenodo
from fakenodo.store import DepositionStore

pytestmark = pytest.mark.integration

V1_UVL = b"features\n    RootV1\n"
V2_UVL = b"features\n    RootV2\n        mandatory\n            Extra\n"
V3_UVL = b"features\n    DraftV3\n"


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


def _create_versioned_uvl(email="old-uvl@example.com"):
    owner = UserRepository().create(email=email, password="secret")
    meta = DSMetaData(
        title="Versioned UVL",
        description="Dataset with multiple UVL versions",
        publication_type=PublicationType.NONE,
        dataset_doi="10.1234/uvl-v2",
        concept_doi="10.1234/uvl-concept",
    )
    db.session.add(meta)
    db.session.flush()
    dataset = DataSet(user_id=owner.id, ds_meta_data_id=meta.id)
    db.session.add(dataset)
    db.session.flush()

    hubfiles = HubfileService()
    specs = [
        (1, "10.1234/uvl-v1", "v1_only.uvl", V1_UVL, "Initial release"),
        (2, "10.1234/uvl-v2", "v2_only.uvl", V2_UVL, "Second release"),
        (3, None, "v3_draft.uvl", V3_UVL, "Unpublished draft"),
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
            title=f"Model v{number}",
            description=f"Model for version {number}",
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

        db.session.add(
            Hubfile(
                name=filename,
                checksum=f"sum-v{number}",
                size=len(content),
                feature_model_id=fm.id,
            )
        )

    db.session.commit()
    return dataset


def _create_versioned_workflow(email="old-wf@example.com"):
    owner = UserRepository().create(email=email, password="secret")
    package = SimpleNamespace(read=lambda: make_zip({"fixtures/v1_note.txt": "only in v1\n"}))
    workflow, issues = WorkflowDatasetService().upload_package(package, owner)
    assert issues == []
    v1_doi = WorkflowPublicationService().publish(workflow)

    versioning = NewVersionService()
    draft = versioning.start(workflow)
    versioning.replace_file(draft, "workflow.yml", WORKFLOW.replace("@v4", "@v5").encode())
    versioning.replace_file(draft, "actionhub.yaml", MANIFEST.replace("1.0.0", "2.0.0").encode())
    versioning.remove_file(draft, "fixtures/v1_note.txt")
    versioning.add_file(draft, "fixtures/v2_note.txt", b"only in v2\n")
    v2_doi = versioning.publish(draft)

    # Open an unpublished v3 draft that must remain hidden from version downloads.
    draft_v3 = versioning.start(db.session.get(BaseDataset, workflow.id))
    versioning.add_file(draft_v3, "fixtures/v3_draft.txt", b"draft only\n")

    workflow = db.session.get(BaseDataset, workflow.id)
    return workflow, v1_doi, v2_doi


def test_opening_older_uvl_version_shows_its_own_files_and_download_links(test_client, uploads):
    with test_client.application.app_context():
        dataset_id = _create_versioned_uvl("uvl-open@example.com").id

    v1_page = test_client.get("/doi/10.1234/uvl-v1/")
    assert v1_page.status_code == 200
    v1_html = v1_page.get_data(as_text=True)
    v1_soup = BeautifulSoup(v1_html, "html.parser")

    assert "v1_only.uvl" in v1_html
    assert "v2_only.uvl" not in v1_html
    assert "v3_draft.uvl" not in v1_html
    assert v1_soup.find(id="download-dataset-button")["href"] == f"/dataset/download/{dataset_id}/v/1"
    assert v1_soup.find(id="download-version-1")["href"] == f"/dataset/download/{dataset_id}/v/1"
    assert v1_soup.find(id="download-version-2")["href"] == f"/dataset/download/{dataset_id}"

    v2_page = test_client.get("/doi/10.1234/uvl-v2/")
    assert v2_page.status_code == 200
    v2_html = v2_page.get_data(as_text=True)
    v2_soup = BeautifulSoup(v2_html, "html.parser")

    assert "v2_only.uvl" in v2_html
    assert "v1_only.uvl" not in v2_html
    assert v2_soup.find(id="download-dataset-button")["href"] == f"/dataset/download/{dataset_id}"


def test_downloading_older_uvl_version_returns_exact_files_and_does_not_count_as_latest(
    test_app, clean_database, uploads
):
    with test_app.app_context():
        dataset_id = _create_versioned_uvl("uvl-dl@example.com").id

    with test_app.test_client() as client:
        old_resp = client.get(f"/dataset/download/{dataset_id}/v/1")
        assert old_resp.status_code == 200
        assert old_resp.mimetype == "application/zip"
        assert f"dataset_{dataset_id}_v1.zip" in old_resp.headers["Content-Disposition"]
        assert _zip_contents(old_resp.data) == {f"dataset_{dataset_id}/v1_only.uvl": V1_UVL}

        # Downloading v1 must not increment the latest download counter.
        with test_app.app_context():
            assert DSDownloadRecord.query.filter_by(dataset_id=dataset_id).count() == 0
            assert DatasetCounterService().counts(dataset_id)["downloads"] == 0

        # The same browser downloading the latest version is still counted once.
        latest_resp = client.get(f"/dataset/download/{dataset_id}")
        assert latest_resp.status_code == 200
        assert _zip_contents(latest_resp.data) == {f"dataset_{dataset_id}/v2_only.uvl": V2_UVL}

        with test_app.app_context():
            assert DSDownloadRecord.query.filter_by(dataset_id=dataset_id).count() == 1
            assert DatasetCounterService().counts(dataset_id)["downloads"] == 1

        # Explicit latest version route also returns v2 and deduplicates per browser.
        latest_explicit = client.get(f"/dataset/download/{dataset_id}/v/2")
        assert latest_explicit.status_code == 200
        assert _zip_contents(latest_explicit.data) == {f"dataset_{dataset_id}/v2_only.uvl": V2_UVL}
        with test_app.app_context():
            assert DatasetCounterService().counts(dataset_id)["downloads"] == 1

        # Unpublished draft (v3) and unknown version return 404.
        assert client.get(f"/dataset/download/{dataset_id}/v/3").status_code == 404
        assert client.get(f"/dataset/download/{dataset_id}/v/99").status_code == 404


def test_opening_and_downloading_older_workflow_version_returns_exact_files_and_does_not_count_as_latest(
    test_app, clean_database, uploads, fakenodo
):
    with test_app.app_context():
        workflow, v1_doi, v2_doi = _create_versioned_workflow("wf-old@example.com")
        workflow_id = workflow.id

    with test_app.test_client() as client:
        v1_page = client.get(f"/doi/{v1_doi}/")
        assert v1_page.status_code == 200
        v1_html = v1_page.get_data(as_text=True)
        v1_soup = BeautifulSoup(v1_html, "html.parser")

        assert "actions/checkout@v4" in v1_html
        assert "actions/checkout@v5" not in v1_html
        assert v1_soup.find(id="download-dataset-button")["href"] == f"/workflow/{workflow_id}/v/1/download"
        assert v1_soup.find(id="download-version-1")["href"] == f"/workflow/{workflow_id}/v/1/download"
        assert v1_soup.find(id="download-version-2")["href"] == f"/workflow/{workflow_id}/download"

        old_resp = client.get(f"/workflow/{workflow_id}/v/1/download")
        assert old_resp.status_code == 200
        assert old_resp.mimetype == "application/zip"
        assert "demo-workflow-1.0.0.zip" in old_resp.headers["Content-Disposition"]
        v1_files = _zip_contents(old_resp.data)
        assert "fixtures/v1_note.txt" in v1_files
        assert "fixtures/v2_note.txt" not in v1_files
        assert b"actions/checkout@v4" in v1_files["workflow.yml"]
        assert b"actions/checkout@v5" not in v1_files["workflow.yml"]

        # Downloading v1 does not count as a download of the latest version.
        with test_app.app_context():
            assert DSDownloadRecord.query.filter_by(dataset_id=workflow_id).count() == 0
            assert DatasetCounterService().counts(workflow_id)["downloads"] == 0

        # Downloading the latest version still counts once for this browser.
        latest_resp = client.get(f"/workflow/{workflow_id}/v/2/download")
        assert latest_resp.status_code == 200
        assert "demo-workflow-2.0.0.zip" in latest_resp.headers["Content-Disposition"]
        v2_files = _zip_contents(latest_resp.data)
        assert "fixtures/v2_note.txt" in v2_files
        assert "fixtures/v1_note.txt" not in v2_files
        assert b"actions/checkout@v5" in v2_files["workflow.yml"]

        with test_app.app_context():
            assert DSDownloadRecord.query.filter_by(dataset_id=workflow_id).count() == 1
            assert DatasetCounterService().counts(workflow_id)["downloads"] == 1

        # Draft v3 and unknown version return 404.
        assert client.get(f"/workflow/{workflow_id}/v/3/download").status_code == 404
        assert client.get(f"/workflow/{workflow_id}/v/99/download").status_code == 404

        v2_page = client.get(f"/doi/{v2_doi}/")
        assert v2_page.status_code == 200
        assert "actions/checkout@v5" in v2_page.get_data(as_text=True)
