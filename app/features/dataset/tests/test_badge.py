"""Dynamic SVG badge with the short title, DOI and downloads of a dataset (#55).

Workflow datasets also show their A-F security grade (#59).
"""

import xml.etree.ElementTree as ET
from datetime import datetime

import pytest

from app import db
from app.features.dataset.badge import (
    GRADE_COLORS,
    UNKNOWN_GRADE_COLOR,
    WARNING_GRADE_COLOR,
    build_badge_svg,
)
from app.features.dataset.models import DatasetVersion, DSDownloadRecord, DSMetaData, DSViewRecord, PublicationType
from app.features.dataset.repositories import DOIMappingRepository
from app.features.dataset.tests.test_integration import _make_dataset, _signup
from app.features.workflow.models import WorkflowDataset, WorkflowVersion
from app.features.workflow.security import GRADE_BANDS, WARNING_GRADES

SVG_NS = "{http://www.w3.org/2000/svg}"


def _texts(svg: str) -> list[str]:
    """Visible texts of the badge, left to right. Parsing also proves the SVG is well-formed."""
    root = ET.fromstring(svg)
    assert root.tag == f"{SVG_NS}svg"
    return [node.text for node in root.iter(f"{SVG_NS}text")]


def _fills(svg: str) -> list[str]:
    """Background colour of each segment, left to right (the gradient overlay is left out)."""
    root = ET.fromstring(svg)
    segments = root.find(f"{SVG_NS}g")
    return [rect.get("fill") for rect in segments.iter(f"{SVG_NS}rect") if not rect.get("fill").startswith("url(")]


@pytest.mark.unit
def test_badge_shows_title_doi_and_downloads():
    svg = build_badge_svg(title="Lint workflow", doi="10.1234/lint", downloads=12)

    assert _texts(svg) == ["Lint workflow", "10.1234/lint", "12 downloads"]


@pytest.mark.unit
def test_badge_uses_singular_for_one_download():
    svg = build_badge_svg(title="Lint workflow", doi="10.1234/lint", downloads=1)

    assert _texts(svg)[-1] == "1 download"


@pytest.mark.unit
def test_badge_shortens_a_long_title():
    svg = build_badge_svg(
        title="Continuous integration workflow for Python packages",
        doi="10.1234/ci",
        downloads=0,
    )

    assert _texts(svg)[0] == "Continuous integration workfl…"
    assert "Python packages" not in svg


@pytest.mark.unit
def test_badge_keeps_a_title_at_the_limit_untouched():
    title = "Thirty characters long title!!"
    assert len(title) == 30

    assert _texts(build_badge_svg(title=title, doi="10.1234/x", downloads=0))[0] == title


@pytest.mark.unit
def test_badge_escapes_markup_in_the_title():
    svg = build_badge_svg(title='<script>x</script> & "co"', doi="10.1234/x", downloads=0)

    root = ET.fromstring(svg)
    assert root.find(f".//{SVG_NS}script") is None
    assert _texts(svg)[0] == '<script>x</script> & "co"'


@pytest.mark.unit
def test_badge_grows_with_its_text():
    short = ET.fromstring(build_badge_svg(title="A", doi="10.1/a", downloads=0))
    long = ET.fromstring(build_badge_svg(title="A much longer title", doi="10.1234/a-long-doi", downloads=0))

    assert float(long.get("width")) > float(short.get("width"))


# ── Security grade (#59) ────────────────────────────────────────────────


@pytest.mark.unit
def test_badge_without_a_grade_has_no_security_segment():
    svg = build_badge_svg(title="Lint workflow", doi="10.1234/lint", downloads=2, grade=None)

    assert _texts(svg) == ["Lint workflow", "10.1234/lint", "2 downloads"]
    assert "security" not in svg


@pytest.mark.unit
def test_badge_shows_the_grade_after_the_downloads():
    svg = build_badge_svg(title="Lint workflow", doi="10.1234/lint", downloads=2, grade="B")

    assert _texts(svg) == ["Lint workflow", "10.1234/lint", "2 downloads", "security B"]
    assert "security B" in ET.fromstring(svg).get("aria-label")


@pytest.mark.unit
@pytest.mark.parametrize(
    "grade, color",
    [
        ("A", "#97ca00"),
        ("B", "#97ca00"),
        ("C", "#dfb317"),
        ("D", "#e05d44"),
        ("E", "#e05d44"),
        ("F", "#e05d44"),
    ],
)
def test_badge_colours_the_grade_by_band(grade, color):
    svg = build_badge_svg(title="Lint workflow", doi="10.1234/lint", downloads=0, grade=grade)

    assert _texts(svg)[-1] == f"security {grade}"
    assert _fills(svg)[-1] == color


@pytest.mark.unit
def test_grade_colours_cover_every_grade_and_flag_the_ones_the_ui_warns_about():
    assert set(GRADE_COLORS) == {grade for _, grade in GRADE_BANDS}
    # Red on the badge is exactly the D/E/F warning that the dataset page shows.
    assert {grade for grade, color in GRADE_COLORS.items() if color == WARNING_GRADE_COLOR} == WARNING_GRADES


@pytest.mark.unit
def test_badge_shows_an_unknown_grade_in_grey():
    svg = build_badge_svg(title="Lint workflow", doi="10.1234/lint", downloads=0, grade="Z")

    assert _texts(svg)[-1] == "security Z"
    assert _fills(svg)[-1] == UNKNOWN_GRADE_COLOR


@pytest.mark.unit
def test_the_grade_segment_does_not_change_the_rest_of_the_badge():
    without = _fills(build_badge_svg(title="Lint workflow", doi="10.1234/lint", downloads=0))
    with_grade = _fills(build_badge_svg(title="Lint workflow", doi="10.1234/lint", downloads=0, grade="A"))

    assert with_grade[:-1] == without


def _add_downloads(dataset_id, count):
    for n in range(count):
        db.session.add(DSDownloadRecord(dataset_id=dataset_id, download_cookie=f"badge-download-{n}"))
    db.session.commit()


@pytest.mark.integration
def test_badge_route_serves_the_svg_with_the_counter_downloads(test_client):
    user_id = _signup(test_client, email="badge@example.com")
    with test_client.application.app_context():
        dataset = _make_dataset(user_id, title="Badged dataset", doi="10.1234/badged")
        _add_downloads(dataset.id, 3)

    response = test_client.get("/doi/10.1234/badged/badge.svg")

    assert response.status_code == 200
    assert response.mimetype == "image/svg+xml"
    assert _texts(response.get_data(as_text=True)) == ["Badged dataset", "10.1234/badged", "3 downloads"]


@pytest.mark.integration
def test_badge_route_does_not_count_a_view(test_client):
    user_id = _signup(test_client, email="badge-views@example.com")
    with test_client.application.app_context():
        dataset_id = _make_dataset(user_id, title="Embedded dataset", doi="10.1234/embedded").id

    response = test_client.get("/doi/10.1234/embedded/badge.svg")

    assert response.status_code == 200
    assert "view_cookie" not in response.headers.get("Set-Cookie", "")
    with test_client.application.app_context():
        assert DSViewRecord.query.filter_by(dataset_id=dataset_id).count() == 0


@pytest.mark.integration
def test_badge_route_redirects_a_superseded_doi(test_client):
    user_id = _signup(test_client, email="badge-old@example.com")
    with test_client.application.app_context():
        _make_dataset(user_id, title="Moved dataset", doi="10.5678/moved")
        DOIMappingRepository().create(dataset_doi_old="10.1234/moved-old", dataset_doi_new="10.5678/moved")

    response = test_client.get("/doi/10.1234/moved-old/badge.svg", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/doi/10.5678/moved/badge.svg")


@pytest.mark.integration
def test_badge_route_404s_for_an_unknown_doi(test_client):
    assert test_client.get("/doi/10.1234/no-such-dataset/badge.svg").status_code == 404


@pytest.mark.integration
def test_badge_is_publicly_cacheable_for_a_short_time(test_client):
    user_id = _signup(test_client, email="badge-cache@example.com")
    with test_client.application.app_context():
        _make_dataset(user_id, title="Cached dataset", doi="10.1234/cached")

    cache_control = test_client.get("/doi/10.1234/cached/badge.svg").cache_control

    assert cache_control.public
    # Short-lived (#58): long enough to absorb embed traffic, short enough
    # that a new download shows up within minutes.
    assert 0 < cache_control.max_age <= 600


@pytest.mark.integration
def test_badge_answers_304_when_the_client_already_has_it(test_client):
    user_id = _signup(test_client, email="badge-etag@example.com")
    with test_client.application.app_context():
        _make_dataset(user_id, title="Tagged dataset", doi="10.1234/tagged")

    etag = test_client.get("/doi/10.1234/tagged/badge.svg").headers["ETag"]
    revalidated = test_client.get("/doi/10.1234/tagged/badge.svg", headers={"If-None-Match": etag})

    assert revalidated.status_code == 304
    assert revalidated.get_data() == b""


@pytest.mark.integration
def test_badge_etag_changes_when_the_downloads_change(test_client):
    user_id = _signup(test_client, email="badge-etag-change@example.com")
    with test_client.application.app_context():
        dataset_id = _make_dataset(user_id, title="Growing dataset", doi="10.1234/growing").id

    etag = test_client.get("/doi/10.1234/growing/badge.svg").headers["ETag"]
    with test_client.application.app_context():
        _add_downloads(dataset_id, 1)
    revalidated = test_client.get("/doi/10.1234/growing/badge.svg", headers={"If-None-Match": etag})

    assert revalidated.status_code == 200
    assert _texts(revalidated.get_data(as_text=True))[-1] == "1 download"


# ── Security grade on the route (#59) ───────────────────────────────────

PINNED_SHA = "a" * 40
# SEC-01..04 all pass: 100/100, grade A.
GRADE_A_YAML = f"""name: Lint
on: push
permissions:
  contents: read
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@{PINNED_SHA}
"""
# Unpinned action (-15), no permissions (-10) and pull_request_target with a
# checkout of the head (-25): 50/100, grade E.
GRADE_E_YAML = """name: Lint
on: pull_request_target
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha }}
"""


def _make_workflow(user_id, title, grade, doi=None, versions=(), concept_doi=None):
    """A workflow dataset with stored *grade*, published with each ``(doi, workflow_yaml)`` in *versions*.

    The stored grade is the one of the latest version, as upload and publication leave it.
    Without *versions* the dataset has no version rows and is found by its *doi*.
    """
    metadata = DSMetaData(
        title=title,
        description=f"Description for {title}",
        publication_type=PublicationType.NONE,
        dataset_doi=versions[-1][0] if versions else doi,
        concept_doi=concept_doi,
    )
    db.session.add(metadata)
    db.session.flush()
    workflow = WorkflowDataset(
        user_id=user_id,
        ds_meta_data_id=metadata.id,
        manifest_json="{}",
        validation_status="published",
        grade=grade,
    )
    db.session.add(workflow)
    db.session.flush()
    for number, (version_doi, workflow_yaml) in enumerate(versions, start=1):
        version = DatasetVersion(dataset_id=workflow.id, number=number, doi=version_doi, published_at=datetime.utcnow())
        db.session.add(version)
        db.session.flush()
        db.session.add(
            WorkflowVersion(
                workflow_dataset_id=workflow.id,
                dataset_version_id=version.id,
                manifest_json="{}",
                workflow_yaml=workflow_yaml,
            )
        )
    db.session.commit()
    return workflow


def _badge(test_client, doi):
    response = test_client.get(f"/doi/{doi}/badge.svg")
    assert response.status_code == 200
    return response.get_data(as_text=True)


@pytest.mark.integration
def test_badge_route_shows_the_grade_of_a_workflow(test_client):
    user_id = _signup(test_client, email="badge-grade@example.com")
    with test_client.application.app_context():
        _make_workflow(user_id, title="Graded workflow", grade="D", doi="10.1234/graded")

    svg = _badge(test_client, "10.1234/graded")

    assert _texts(svg) == ["Graded workflow", "10.1234/graded", "0 downloads", "security D"]
    assert _fills(svg)[-1] == "#e05d44"


@pytest.mark.integration
def test_badge_route_hides_the_grade_of_a_workflow_without_one(test_client):
    user_id = _signup(test_client, email="badge-ungraded@example.com")
    with test_client.application.app_context():
        _make_workflow(user_id, title="Ungraded workflow", grade=None, doi="10.1234/ungraded")

    svg = _badge(test_client, "10.1234/ungraded")

    assert _texts(svg) == ["Ungraded workflow", "10.1234/ungraded", "0 downloads"]


@pytest.mark.integration
def test_badge_route_leaves_uvl_datasets_unchanged(test_client):
    user_id = _signup(test_client, email="badge-uvl@example.com")
    with test_client.application.app_context():
        _make_dataset(user_id, title="UVL dataset", doi="10.1234/uvl")

    svg = _badge(test_client, "10.1234/uvl")

    assert _texts(svg) == ["UVL dataset", "10.1234/uvl", "0 downloads"]
    assert "security" not in svg


@pytest.mark.integration
def test_badge_route_shows_the_grade_of_the_version_the_doi_names(test_client):
    user_id = _signup(test_client, email="badge-versions@example.com")
    with test_client.application.app_context():
        # v1 was graded E; v2 fixed it and the dataset now stores A.
        _make_workflow(
            user_id,
            title="Fixed workflow",
            grade="A",
            versions=[("10.1234/fixed.v1", GRADE_E_YAML), ("10.1234/fixed.v2", GRADE_A_YAML)],
            concept_doi="10.1234/fixed",
        )

    assert _texts(_badge(test_client, "10.1234/fixed.v1"))[-1] == "security E"
    assert _texts(_badge(test_client, "10.1234/fixed.v2"))[-1] == "security A"
    # The concept DOI names the latest version.
    assert _texts(_badge(test_client, "10.1234/fixed"))[-1] == "security A"


@pytest.mark.integration
def test_badge_route_uses_the_stored_grade_for_the_latest_version(test_client):
    user_id = _signup(test_client, email="badge-stored@example.com")
    with test_client.application.app_context():
        # The stored grade is what the dataset page shows, so the badge follows
        # it for the latest version instead of evaluating the YAML again.
        _make_workflow(
            user_id,
            title="Stored workflow",
            grade="B",
            versions=[("10.1234/stored.v1", GRADE_A_YAML)],
            concept_doi="10.1234/stored",
        )

    assert _texts(_badge(test_client, "10.1234/stored.v1"))[-1] == "security B"
    assert _texts(_badge(test_client, "10.1234/stored"))[-1] == "security B"


@pytest.mark.integration
@pytest.mark.parametrize("broken_yaml", ["- not a mapping\n", "jobs: [unclosed\n"], ids=["not-a-mapping", "bad-syntax"])
def test_badge_route_hides_the_grade_of_an_old_version_that_cannot_be_evaluated(test_client, broken_yaml):
    user_id = _signup(test_client, email="badge-broken@example.com")
    with test_client.application.app_context():
        _make_workflow(
            user_id,
            title="Broken workflow",
            grade="A",
            versions=[("10.1234/broken.v1", broken_yaml), ("10.1234/broken.v2", GRADE_A_YAML)],
        )

    svg = _badge(test_client, "10.1234/broken.v1")

    assert _texts(svg) == ["Broken workflow", "10.1234/broken.v1", "0 downloads"]


@pytest.mark.integration
def test_badge_etag_changes_when_the_grade_changes(test_client):
    user_id = _signup(test_client, email="badge-etag-grade@example.com")
    with test_client.application.app_context():
        workflow_id = _make_workflow(user_id, title="Regraded workflow", grade="A", doi="10.1234/regraded").id

    etag = test_client.get("/doi/10.1234/regraded/badge.svg").headers["ETag"]
    with test_client.application.app_context():
        db.session.get(WorkflowDataset, workflow_id).grade = "D"
        db.session.commit()
    revalidated = test_client.get("/doi/10.1234/regraded/badge.svg", headers={"If-None-Match": etag})

    # A cached badge with the old grade is not reused.
    assert revalidated.status_code == 200
    assert revalidated.headers["ETag"] != etag
    assert _texts(revalidated.get_data(as_text=True))[-1] == "security D"
