"""New major version of a published dataset against fakenodo (#38)."""

import hashlib
import io
import os
from types import SimpleNamespace

import pytest

from app import db
from app.features.auth.repositories import UserRepository
from app.features.dataset.models import BaseDataset, DataSet, DatasetVersion, DSMetaData, PublicationType
from app.features.dataset.versioning import NewVersionService, VersionError, VersionPublicationError
from app.features.featuremodel.models import FeatureModel, FMMetaData
from app.features.hubfile.models import Hubfile
from app.features.hubfile.services import HubfileService
from app.features.workflow.lifecycle import WorkflowPublicationService
from app.features.workflow.models import ValidationStatus
from app.features.workflow.services import WorkflowDatasetService
from app.features.workflow.tests.test_lifecycle import FakenodoRequests
from app.features.workflow.tests.test_package import MANIFEST, WORKFLOW, make_zip
from app.features.zenodo.services import ZenodoService
from fakenodo.app import create_app as create_fakenodo
from fakenodo.store import DepositionStore

pytestmark = pytest.mark.integration

UVL_V1 = b"features\n    Root\n        optional\n            A\n"
UVL_V2 = b"features\n    Root\n        optional\n            A\n            B\n"


class VersionedFakenodoRequests(FakenodoRequests):
    """``FakenodoRequests`` plus ``DELETE``, used to replace the files of a draft."""

    def delete(self, url, params=None, headers=None):
        path = self._path(url)
        self.calls.append(("DELETE", path))
        return self._wrap(self.client.delete(path))


@pytest.fixture
def fakenodo(tmp_path, monkeypatch):
    app = create_fakenodo(DepositionStore(tmp_path / "fakenodo.sqlite3"))
    app.config["TESTING"] = True
    monkeypatch.setenv("ZENODO_API_URL", "http://fakenodo:8000/api/deposit/depositions")
    fake = VersionedFakenodoRequests(app.test_client())
    monkeypatch.setattr("app.features.zenodo.services.requests", fake)
    return SimpleNamespace(requests=fake, store=app.extensions["fakenodo_store"])


@pytest.fixture
def uploads(tmp_path, monkeypatch):
    monkeypatch.setenv("WORKING_DIR", str(tmp_path))
    return tmp_path


def _owner(email):
    return UserRepository().create(email=email, password="secret")


def _login(test_client, email):
    response = test_client.post(
        "/login",
        data={"email": email, "password": "secret"},
        follow_redirects=False,
    )
    assert response.status_code in (302, 303)


def _md5(data: bytes) -> str:
    return hashlib.md5(data, usedforsecurity=False).hexdigest()


def published_uvl_dataset(owner):
    """A UVL dataset whose v1 (``model.uvl``) is published in fakenodo."""
    meta = DSMetaData(title="UVL with versions", description="desc", publication_type=PublicationType.NONE)
    db.session.add(meta)
    db.session.flush()
    dataset = DataSet(user_id=owner.id, ds_meta_data_id=meta.id)
    db.session.add(dataset)
    db.session.flush()
    version = DatasetVersion(dataset_id=dataset.id, number=1)
    db.session.add(version)
    db.session.flush()
    fm_meta = FMMetaData(uvl_filename="model.uvl", title="Model", description="", publication_type=PublicationType.NONE)
    feature_model = FeatureModel(data_set_id=dataset.id, dataset_version_id=version.id, fm_meta_data=fm_meta)
    feature_model.files = [Hubfile(name="model.uvl", checksum=_md5(UVL_V1), size=len(UVL_V1))]
    db.session.add(feature_model)
    db.session.commit()

    directory = HubfileService().version_directory(dataset, version)
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, "model.uvl"), "wb") as handle:
        handle.write(UVL_V1)

    zenodo = ZenodoService()
    deposition = zenodo.create_new_deposition(dataset)
    zenodo.upload_file(dataset, deposition["id"], feature_model)
    zenodo.publish_deposition(deposition["id"])
    published = zenodo.get_deposition(deposition["id"])
    version.deposition_id = deposition["id"]
    version.doi = published["doi"]
    meta.deposition_id = deposition["id"]
    meta.dataset_doi = published["doi"]
    meta.conceptrecid = deposition["conceptrecid"]
    meta.concept_doi = published["conceptdoi"]
    db.session.commit()
    return dataset


def published_workflow(owner):
    package = SimpleNamespace(read=lambda: make_zip({"fixtures/input.txt": "x"}))
    workflow, issues = WorkflowDatasetService().upload_package(package, owner)
    assert issues == []
    WorkflowPublicationService().publish(workflow)
    return workflow


# ── UVL ─────────────────────────────────────────────────────────────────


def test_uvl_new_version_gets_a_new_doi_and_keeps_the_old_files(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        dataset = published_uvl_dataset(_owner("uvl-v2@example.com"))
        first = dataset.latest_published_dataset_version()
        first_doi, concept_doi = first.doi, dataset.ds_meta_data.concept_doi
        service = NewVersionService()

        draft = service.start(dataset, change_note="Adds feature B")
        service.replace_file(draft, "model.uvl", UVL_V2)
        service.add_file(draft, "extra.uvl", UVL_V1, title="Extra model")
        doi = service.publish(draft)

        dataset = db.session.get(BaseDataset, dataset.id)
        second = dataset.latest_published_dataset_version()
        assert second.number == 2 and second.doi == doi != first_doi
        assert second.change_note == "Adds feature B"
        assert dataset.ds_meta_data.dataset_doi == doi
        assert dataset.ds_meta_data.concept_doi == concept_doi

        # The old version keeps its files and DOI, on disk and in fakenodo.
        hubfiles = HubfileService()
        old_path = os.path.join(hubfiles.read_directory(dataset, first), "model.uvl")
        assert open(old_path, "rb").read() == UVL_V1
        assert [file.name for file in first.files()] == ["model.uvl"]
        assert first.doi == first_doi
        assert sorted(file.name for file in second.files()) == ["extra.uvl", "model.uvl"]

        old, new = fakenodo.store.get(first.deposition_id), fakenodo.store.get(second.deposition_id)
        assert old["conceptdoi"] == new["conceptdoi"] == concept_doi
        assert old["doi"] == first_doi and new["doi"] == doi
        assert [file["filename"] for file in old["files"]] == ["model.uvl"]
        assert sorted(file["filename"] for file in new["files"]) == ["extra.uvl", "model.uvl"]

        # Visitors see the current version only, never both.
        assert sorted(file.name for file in dataset.files()) == ["extra.uvl", "model.uvl"]
        assert len(dataset.current_feature_models()) == 2


def test_invalid_uvl_is_rejected_and_the_draft_is_unchanged(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        dataset = published_uvl_dataset(_owner("uvl-bad@example.com"))
        service = NewVersionService()
        draft = service.start(dataset)

        with pytest.raises(VersionError) as error:
            service.replace_file(draft, "model.uvl", b"features\n    Root {{{\n")
        assert error.value.issues

        path = HubfileService().get_path_by_hubfile(draft.files()[0])
        assert open(path, "rb").read() == UVL_V1
        with pytest.raises(VersionError):
            service.add_file(draft, "notes.txt", b"hello")
        with pytest.raises(VersionError):
            service.add_file(draft, "../escape.uvl", UVL_V1)


def test_a_draft_must_change_some_file_and_keep_one_model(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        dataset = published_uvl_dataset(_owner("uvl-same@example.com"))
        service = NewVersionService()
        draft = service.start(dataset)

        with pytest.raises(VersionError, match="no cambia"):
            service.publish(draft)
        with pytest.raises(VersionError, match="al menos un modelo"):
            service.remove_file(draft, "model.uvl")

        service.add_file(draft, "extra.uvl", UVL_V2)
        service.remove_file(draft, "model.uvl")
        assert [file.name for file in draft.files()] == ["extra.uvl"]
        assert service.publish(draft)


# ── Workflow ────────────────────────────────────────────────────────────


def test_workflow_new_version_is_revalidated_and_published(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        workflow = published_workflow(_owner("wf-v2@example.com"))
        first = workflow.latest_published_dataset_version()
        workflow.grade, workflow.security_score = "B", 80
        db.session.commit()
        service = NewVersionService()

        draft = service.start(workflow)
        new_workflow = WORKFLOW.replace("actions/checkout@v4", "actions/setup-python@v5")
        service.replace_file(draft, "workflow.yml", new_workflow.encode())
        service.replace_file(draft, "actionhub.yaml", MANIFEST.replace("1.0.0", "2.0.0").encode())
        service.add_file(draft, "CHANGELOG.md", b"## 2.0.0\n\n- New step.\n")
        service.remove_file(draft, "fixtures/input.txt")
        doi = service.publish(draft)

        workflow = db.session.get(BaseDataset, workflow.id)
        second = workflow.latest_published_dataset_version()
        assert second.number == 2 and second.doi == doi != first.doi
        assert workflow.validation_status == ValidationStatus.PUBLISHED
        assert workflow.latest_version() is second.workflow_version
        assert "setup-python" in second.workflow_version.workflow_yaml
        assert second.workflow_version.workflow_metadata["actions"] == ["actions/setup-python@v5"]
        assert '"version": "2.0.0"' in workflow.manifest_json
        # L4 (#18) recalculates the grade from v2's YAML (unpinned action -15, no permissions -10).
        assert (workflow.grade, workflow.security_score) == ("C", 75)

        assert "actions/checkout@v4" in first.workflow_version.workflow_yaml
        assert sorted(file.name for file in first.workflow_version.files) == sorted(
            ["actionhub.yaml", "workflow.yml", "README.md", "LICENSE", "fixtures/input.txt"]
        )
        assert sorted(file.name for file in workflow.files()) == sorted(
            ["actionhub.yaml", "workflow.yml", "README.md", "LICENSE", "CHANGELOG.md"]
        )
        new = fakenodo.store.get(second.deposition_id)
        assert "fixtures__input.txt" not in [file["filename"] for file in new["files"]]
        assert new["conceptdoi"] == workflow.ds_meta_data.concept_doi


def test_workflow_version_must_pass_l1_l2_and_bump_the_manifest_major(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        workflow = published_workflow(_owner("wf-invalid@example.com"))
        service = NewVersionService()
        draft = service.start(workflow)

        service.replace_file(draft, "workflow.yml", b"name: Broken\non: push\njobs: {}\n")
        service.replace_file(draft, "actionhub.yaml", MANIFEST.replace("1.0.0", "2.0.0").encode())
        with pytest.raises(VersionError) as error:
            service.publish(draft)
        assert error.value.issues

        service.replace_file(draft, "workflow.yml", WORKFLOW.replace("@v4", "@v5").encode())
        service.replace_file(draft, "actionhub.yaml", MANIFEST.replace("1.0.0", "1.1.0").encode())
        with pytest.raises(VersionError) as error:
            service.publish(draft)
        assert any(issue.field == "version" for issue in error.value.issues)

        assert draft.doi is None and draft.deposition_id is None
        with pytest.raises(VersionError, match="obligatorio"):
            service.remove_file(draft, "workflow.yml")


def test_failed_publication_keeps_the_draft_and_can_be_retried(test_app, test_client, uploads, fakenodo, monkeypatch):
    with test_app.app_context():
        workflow = published_workflow(_owner("wf-retry@example.com"))
        first_doi = workflow.ds_meta_data.dataset_doi
        workflow.grade, workflow.security_score = "A", 95
        db.session.commit()
        service = NewVersionService()
        draft = service.start(workflow)
        service.replace_file(draft, "workflow.yml", WORKFLOW.replace("@v4", "@v5").encode())
        service.replace_file(draft, "actionhub.yaml", MANIFEST.replace("1.0.0", "2.0.0").encode())

        original = ZenodoService.publish_deposition
        monkeypatch.setattr(ZenodoService, "publish_deposition", lambda self, deposition_id: 1 / 0)
        with pytest.raises(VersionPublicationError):
            service.publish(draft)

        db.session.expire_all()
        draft = db.session.get(DatasetVersion, draft.id)
        assert draft.doi is None and draft.deposition_id is not None
        assert workflow.ds_meta_data.dataset_doi == first_doi
        # v1 is still the published version, so it keeps its L4 grade.
        assert (workflow.grade, workflow.security_score) == ("A", 95)

        monkeypatch.setattr(ZenodoService, "publish_deposition", original)
        doi = service.publish(draft)
        assert doi != first_doi
        assert len(fakenodo.store.list_versions(workflow.ds_meta_data.conceptrecid)) == 2
        assert (workflow.grade, workflow.security_score) == ("C", 75)


def test_retry_recovers_the_doi_when_zenodo_published_but_did_not_answer(
    test_app, test_client, uploads, fakenodo, monkeypatch
):
    with test_app.app_context():
        workflow = published_workflow(_owner("wf-lost-answer@example.com"))
        workflow.grade, workflow.security_score = "B", 85
        db.session.commit()
        service = NewVersionService()
        draft = service.start(workflow)
        service.replace_file(draft, "workflow.yml", WORKFLOW.replace("@v4", "@v5").encode())
        service.replace_file(draft, "actionhub.yaml", MANIFEST.replace("1.0.0", "2.0.0").encode())

        # The deposition is published, then reading it back fails.
        original_publish = ZenodoService.publish_deposition
        original_get = ZenodoService.get_deposition
        state = {"published": False}

        def publish_then_break(self, deposition_id):
            result = original_publish(self, deposition_id)
            state["published"] = True
            return result

        def get_after_publish_fails(self, deposition_id):
            if state["published"]:
                raise RuntimeError("Zenodo timed out")
            return original_get(self, deposition_id)

        monkeypatch.setattr(ZenodoService, "publish_deposition", publish_then_break)
        monkeypatch.setattr(ZenodoService, "get_deposition", get_after_publish_fails)
        with pytest.raises(VersionPublicationError):
            service.publish(draft)

        db.session.expire_all()
        draft = db.session.get(DatasetVersion, draft.id)
        remote = fakenodo.store.get(draft.deposition_id)
        assert remote["state"] == "done" and draft.doi is None
        assert (workflow.grade, workflow.security_score) == ("B", 85)

        # The retry reads the DOI instead of touching the published deposition.
        monkeypatch.setattr(ZenodoService, "publish_deposition", original_publish)
        monkeypatch.setattr(ZenodoService, "get_deposition", original_get)
        calls_before = len(fakenodo.requests.calls)
        doi = service.publish(draft)

        retry_calls = fakenodo.requests.calls[calls_before:]
        assert doi == remote["doi"]
        assert [method for method, _ in retry_calls] == ["GET"]
        assert workflow.ds_meta_data.dataset_doi == doi
        assert (workflow.grade, workflow.security_score) == ("C", 75)


# ── Rules ───────────────────────────────────────────────────────────────


def test_only_published_datasets_get_a_new_version_and_drafts_are_unique(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        owner = _owner("wf-rules@example.com")
        package = SimpleNamespace(read=lambda: make_zip())
        unpublished, _ = WorkflowDatasetService().upload_package(package, owner)
        service = NewVersionService()
        with pytest.raises(VersionError, match="publicado"):
            service.start(unpublished)

        workflow = published_workflow(owner)
        draft = service.start(workflow)
        assert service.start(workflow) is draft
        assert service.draft_for(workflow) is draft
        assert workflow.latest_version() is workflow.latest_published_dataset_version().workflow_version

        published = workflow.latest_published_dataset_version()
        with pytest.raises(VersionError, match="ya está publicada"):
            service.replace_file(published, "workflow.yml", b"x")

        directory = HubfileService().version_directory(workflow, draft)
        service.discard(draft)
        assert not os.path.isdir(directory)
        assert [version.number for version in db.session.get(BaseDataset, workflow.id).dataset_versions] == [1]


# ── UI (#39) ──────────────────────────────────────────────────────────────


def test_new_version_ui_is_owner_only_and_starts_a_draft(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        dataset = published_uvl_dataset(_owner("ui-owner@example.com"))
        _owner("ui-stranger@example.com")
        dataset_id, doi = dataset.id, dataset.ds_meta_data.dataset_doi

    _login(test_client, "ui-owner@example.com")
    owner_page = test_client.get(f"/doi/{doi}/").get_data(as_text=True)
    assert 'id="new-version-button"' in owner_page

    editor = test_client.get(f"/dataset/{dataset_id}/new-version")
    assert editor.status_code == 200
    assert "Start a new version" in editor.get_data(as_text=True)

    started = test_client.post(
        f"/dataset/{dataset_id}/new-version/start",
        data={"change_note": "UI release"},
        follow_redirects=True,
    )
    body = started.get_data(as_text=True)
    assert started.status_code == 200
    assert "Files in draft v2" in body
    assert "Publishing this draft will create version 2 with a new DOI" in body

    test_client.get("/logout")
    _login(test_client, "ui-stranger@example.com")
    assert test_client.get(f"/dataset/{dataset_id}/new-version").status_code == 403
    assert test_client.post(f"/dataset/{dataset_id}/new-version/start", data={}).status_code == 403
    assert 'id="new-version-button"' not in test_client.get(f"/doi/{doi}/").get_data(as_text=True)


def test_owner_can_add_replace_remove_and_publish_from_the_ui(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        dataset = published_uvl_dataset(_owner("ui-flow@example.com"))
        dataset_id, first_doi = dataset.id, dataset.ds_meta_data.dataset_doi

    _login(test_client, "ui-flow@example.com")
    test_client.post(
        f"/dataset/{dataset_id}/new-version/start",
        data={"change_note": "Prepared in the UI"},
    )

    added = test_client.post(
        f"/dataset/{dataset_id}/new-version/files/add",
        data={"file": (io.BytesIO(UVL_V1), "extra.uvl"), "name": "", "title": "Extra model"},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert added.status_code == 200
    assert "extra.uvl added to the draft" in added.get_data(as_text=True)

    replaced = test_client.post(
        f"/dataset/{dataset_id}/new-version/files/replace",
        data={"name": "model.uvl", "file": (io.BytesIO(UVL_V2), "model.uvl")},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert replaced.status_code == 200

    removed = test_client.post(
        f"/dataset/{dataset_id}/new-version/files/remove",
        data={"name": "extra.uvl"},
        follow_redirects=True,
    )
    assert removed.status_code == 200

    noted = test_client.post(
        f"/dataset/{dataset_id}/new-version/note",
        data={"change_note": "Published from the UI"},
        follow_redirects=True,
    )
    assert noted.status_code == 200

    published = test_client.post(
        f"/dataset/{dataset_id}/new-version/publish",
        data={},
        follow_redirects=True,
    )
    assert published.status_code == 200
    assert "Version 2" in published.get_data(as_text=True)

    with test_app.app_context():
        dataset = db.session.get(BaseDataset, dataset_id)
        first = dataset.get_version_by_number(1)
        second = dataset.latest_published_dataset_version()
        assert second.number == 2
        assert second.change_note == "Published from the UI"
        assert second.doi and second.doi != first_doi
        assert dataset.ds_meta_data.dataset_doi == second.doi
        assert [file.name for file in second.files()] == ["model.uvl"]
        old_path = os.path.join(HubfileService().read_directory(dataset, first), "model.uvl")
        assert open(old_path, "rb").read() == UVL_V1
        new_path = HubfileService().get_path_by_hubfile(second.files()[0])
        assert open(new_path, "rb").read() == UVL_V2


def test_workflow_owner_sees_the_new_version_action_and_editor(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        workflow = published_workflow(_owner("wf-ui@example.com"))
        workflow_id = workflow.id

    _login(test_client, "wf-ui@example.com")
    detail = test_client.get(f"/workflow/{workflow_id}").get_data(as_text=True)
    assert 'id="new-version-button"' in detail

    editor = test_client.get(f"/dataset/{workflow_id}/new-version")
    assert editor.status_code == 200
    assert "Start a new version" in editor.get_data(as_text=True)

    started = test_client.post(
        f"/dataset/{workflow_id}/new-version/start",
        data={"change_note": "Workflow UI"},
        follow_redirects=True,
    )
    body = started.get_data(as_text=True)
    assert started.status_code == 200
    assert "Files in draft v2" in body
    assert "actionhub.yaml" in body


def _seeded_uvl_dataset(owner, deposition_id=1, doi="10.1234/dataset1"):
    """A UVL dataset seeded directly in MariaDB without a matching fakenodo deposition."""
    meta = DSMetaData(
        deposition_id=deposition_id,
        title="Seeded UVL dataset",
        description="Seeded without concept_doi or fakenodo record",
        publication_type=PublicationType.DATA_MANAGEMENT_PLAN,
        publication_doi=doi,
        dataset_doi=doi,
        tags="tag1, tag2",
    )
    db.session.add(meta)
    db.session.flush()
    dataset = DataSet(user_id=owner.id, ds_meta_data_id=meta.id)
    db.session.add(dataset)
    db.session.flush()
    version = DatasetVersion(dataset_id=dataset.id, number=1, deposition_id=deposition_id, doi=doi)
    db.session.add(version)
    db.session.flush()
    fm_meta = FMMetaData(uvl_filename="model.uvl", title="Model", description="", publication_type=PublicationType.NONE)
    feature_model = FeatureModel(data_set_id=dataset.id, dataset_version_id=version.id, fm_meta_data=fm_meta)
    feature_model.files = [Hubfile(name="model.uvl", checksum="seeded-checksum", size=len(UVL_V1))]
    db.session.add(feature_model)
    db.session.commit()

    directory = HubfileService().version_directory(dataset, version)
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, "model.uvl"), "wb") as handle:
        handle.write(UVL_V1)
    return dataset


def test_seeded_dataset_without_concept_doi_can_open_editor_and_publish_v2(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        dataset = _seeded_uvl_dataset(_owner("seeded-owner@example.com"))
        dataset_id = dataset.id

    _login(test_client, "seeded-owner@example.com")
    started = test_client.post(
        f"/dataset/{dataset_id}/new-version/start",
        data={"change_note": "Add extra model"},
        follow_redirects=True,
    )
    body = started.get_data(as_text=True)
    assert started.status_code == 200
    assert "Files in draft v2" in body
    assert "not assigned" in body

    added = test_client.post(
        f"/dataset/{dataset_id}/new-version/files/add",
        data={"file": (io.BytesIO(UVL_V2), "extra.uvl"), "name": "", "title": "Extra model"},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert added.status_code == 200

    published = test_client.post(
        f"/dataset/{dataset_id}/new-version/publish",
        data={},
        follow_redirects=True,
    )
    assert published.status_code == 200
    assert "Version 2" in published.get_data(as_text=True)

    with test_app.app_context():
        dataset = db.session.get(BaseDataset, dataset_id)
        first = dataset.get_version_by_number(1)
        second = dataset.latest_published_dataset_version()
        assert first.doi == "10.1234/dataset1"
        assert second.number == 2
        assert second.doi and second.doi != first.doi
        assert dataset.ds_meta_data.concept_doi is not None
        assert dataset.ds_meta_data.conceptrecid is not None
        assert fakenodo.store.get(first.deposition_id)["conceptdoi"] == dataset.ds_meta_data.concept_doi
        assert fakenodo.store.get(second.deposition_id)["conceptdoi"] == dataset.ds_meta_data.concept_doi
        assert [file.name for file in first.files()] == ["model.uvl"]
        assert sorted(file.name for file in second.files()) == ["extra.uvl", "model.uvl"]


def test_seeded_dataset_does_not_collide_with_unrelated_fakenodo_deposition(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        owner = _owner("seeded-collision@example.com")
        other = published_uvl_dataset(owner)
        other_deposition_id = other.latest_published_dataset_version().deposition_id
        other_concept = other.ds_meta_data.concept_doi

        seeded = _seeded_uvl_dataset(owner, deposition_id=other_deposition_id, doi="10.1234/dataset1")
        service = NewVersionService()
        draft = service.start(seeded, change_note="No collision")
        service.add_file(draft, "extra.uvl", UVL_V2)
        doi = service.publish(draft)

        seeded = db.session.get(BaseDataset, seeded.id)
        assert doi != other.ds_meta_data.dataset_doi
        assert seeded.ds_meta_data.concept_doi != other_concept
        assert seeded.get_version_by_number(1).deposition_id != other_deposition_id


def test_seeded_workflow_without_deposition_id_can_publish_v2(test_app, test_client, uploads, fakenodo):
    with test_app.app_context():
        owner = _owner("seeded-wf@example.com")
        package = SimpleNamespace(read=lambda: make_zip({"fixtures/input.txt": "x"}))
        workflow, issues = WorkflowDatasetService().upload_package(package, owner)
        assert issues == []
        v1 = workflow.latest_dataset_version()
        v1.doi = "10.1234/workflow1"
        workflow.ds_meta_data.dataset_doi = "10.1234/workflow1"
        workflow.validation_status = ValidationStatus.PUBLISHED
        db.session.commit()

        service = NewVersionService()
        draft = service.start(workflow, change_note="v2 from seed")
        service.replace_file(draft, "workflow.yml", WORKFLOW.replace("@v4", "@v5").encode())
        service.replace_file(draft, "actionhub.yaml", MANIFEST.replace("1.0.0", "2.0.0").encode())
        doi = service.publish(draft)

        workflow = db.session.get(BaseDataset, workflow.id)
        assert workflow.get_version_by_number(1).doi == "10.1234/workflow1"
        assert workflow.get_version_by_number(1).deposition_id is not None
        assert workflow.latest_published_dataset_version().doi == doi
        assert workflow.ds_meta_data.concept_doi is not None


def test_zenodo_server_error_during_previous_lookup_does_not_bootstrap(
    test_app, test_client, uploads, fakenodo, monkeypatch
):
    with test_app.app_context():
        dataset = _seeded_uvl_dataset(_owner("seeded-500@example.com"))
        service = NewVersionService()
        draft = service.start(dataset)
        service.add_file(draft, "extra.uvl", UVL_V2)

        monkeypatch.setattr(
            "app.features.zenodo.services.requests.get",
            lambda *args, **kwargs: SimpleNamespace(status_code=500, json=lambda: {"message": "boom"}),
        )
        with pytest.raises(VersionPublicationError):
            service.publish(draft)

        assert fakenodo.store.list() == []
