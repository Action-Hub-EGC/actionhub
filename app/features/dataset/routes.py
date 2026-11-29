import logging
import uuid

from flask import (
    Response,
    abort,
    jsonify,
    make_response,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from flask_login import current_user, login_required

from app.features.dataset import dataset_bp
from app.features.dataset.badge import build_badge_svg
from app.features.dataset.blocks import blocks_for
from app.features.dataset.forms import DataSetForm
from app.features.dataset.services import (
    DataSetService,
    DOIMappingService,
    DOIResolutionService,
    DSDownloadRecordService,
    DSViewRecordService,
)
from app.features.metrics.services import DatasetCounterService

logger = logging.getLogger(__name__)

# Seconds a badge may be reused before revalidating (#58).
BADGE_MAX_AGE = 300


dataset_service = DataSetService()
doi_mapping_service = DOIMappingService()
doi_resolution_service = DOIResolutionService()
ds_view_record_service = DSViewRecordService()
dataset_counter_service = DatasetCounterService()


@dataset_bp.route("/dataset/upload", methods=["GET"])
@login_required
def create_dataset():
    return render_template("dataset/upload_dataset.html", form=DataSetForm())


@dataset_bp.route("/dataset/upload", methods=["POST"])
@login_required
def upload_dataset():
    form = DataSetForm()
    if not form.validate_on_submit():
        return jsonify({"message": form.errors}), 400

    result = dataset_service.upload_dataset(form=form, current_user=current_user)
    return jsonify({"message": result["message"]}), result["code"]


@dataset_bp.route("/dataset/list", methods=["GET", "POST"])
@login_required
def list_dataset():
    return render_template(
        "dataset/list_datasets.html",
        datasets=dataset_service.get_synchronized(current_user.id),
        local_datasets=dataset_service.get_unsynchronized(current_user.id),
    )


@dataset_bp.route("/dataset/file/upload", methods=["POST"])
@login_required
def upload():
    result = dataset_service.save_temp_uvl(request.files.get("file"), current_user)
    payload = {"message": result["message"]}
    if "filename" in result:
        payload["filename"] = result["filename"]
    return jsonify(payload), result["code"]


@dataset_bp.route("/dataset/file/delete", methods=["POST"])
@login_required
def delete():
    filename = (request.get_json() or {}).get("file")
    result = dataset_service.delete_temp_file(filename, current_user)
    payload = {k: result[k] for k in ("message", "error") if k in result}
    return jsonify(payload), result["code"]


def _resolve_download_version(dataset, version_number: int | None):
    """Return ``(version, is_older)`` for a download route (#44).

    Explicit version URLs serve only published versions so open drafts never
    leak. When the requested version is older than the latest published one,
    ``is_older`` is ``True`` so the download is not counted as a download of
    the latest version.
    """
    latest = dataset.latest_published_dataset_version()
    if version_number is None:
        return None, False
    version = dataset.get_version_by_number(version_number)
    if version is None or not version.is_published():
        abort(404)
    is_older = latest is not None and version.id != latest.id
    return version, is_older


@dataset_bp.route("/dataset/download/<int:dataset_id>", methods=["GET"])
@dataset_bp.route("/dataset/download/<int:dataset_id>/v/<int:version_number>", methods=["GET"])
def download_dataset(dataset_id, version_number=None):
    dataset = dataset_service.get_or_404(dataset_id)
    version, is_older = _resolve_download_version(dataset, version_number)
    tmp_dir, zip_name = dataset_service.build_download_archive(dataset, version=version)

    download_name = f"dataset_{dataset.id}_v{version.number}.zip" if version is not None else zip_name
    resp = make_response(
        send_from_directory(
            tmp_dir,
            zip_name,
            as_attachment=True,
            download_name=download_name,
            mimetype="application/zip",
        )
    )
    if not is_older:
        cookie = request.cookies.get("download_cookie") or str(uuid.uuid4())
        if not request.cookies.get("download_cookie"):
            # Two years, matching hubfile: a session cookie made the download
            # dedupe reset whenever the browser closed.
            resp.set_cookie("download_cookie", cookie, max_age=60 * 60 * 24 * 365 * 2)
        DSDownloadRecordService().record_download(current_user, dataset_id, cookie)
    return resp


@dataset_bp.route("/doi/<path:doi>/", methods=["GET"])
def subdomain_index(doi):

    # Check if the DOI is an old DOI
    new_doi = doi_mapping_service.get_new_doi(doi)
    if new_doi:
        # Redirect to the same path with the new DOI
        return redirect(url_for("dataset.subdomain_index", doi=new_doi), code=302)

    # Version DOI, concept DOI or the DOI of a dataset without versions (#40)
    resolved = doi_resolution_service.resolve(doi)
    if resolved is None:
        return _unknown_doi(doi)

    dataset = resolved.dataset

    # Save the cookie to the user's browser
    user_cookie = ds_view_record_service.create_cookie(dataset=dataset)
    counts = dataset_counter_service.counts(dataset.id)
    resp = make_response(
        render_template(
            "dataset/view_dataset.html",
            dataset=dataset,
            counts=counts,
            blocks=blocks_for(dataset.type),
            # The version this DOI names, and whether it is the concept DOI.
            dataset_version=resolved.version,
            is_concept_doi=resolved.is_concept,
        )
    )
    resp.set_cookie("view_cookie", user_cookie, max_age=60 * 60 * 24 * 365 * 2)

    return resp


def _unknown_doi(doi):
    """404 page that says which DOI was not found (#40)."""
    return render_template("404.html", message=f"No dataset has the DOI {doi}."), 404


@dataset_bp.route("/doi/<path:doi>/badge.svg", methods=["GET"])
def doi_badge(doi):
    """Embeddable SVG badge (#55). It does not record a view: embeds are not visits."""
    new_doi = doi_mapping_service.get_new_doi(doi)
    if new_doi:
        return redirect(url_for("dataset.doi_badge", doi=new_doi), code=302)

    # Badges embedded with the DOI of an older version keep working (#40).
    resolved = doi_resolution_service.resolve(doi)
    if resolved is None:
        abort(404)

    dataset = resolved.dataset
    downloads = dataset_counter_service.counts(dataset.id)["downloads"]
    svg = build_badge_svg(title=dataset.ds_meta_data.title, doi=doi, downloads=downloads)
    resp = Response(svg, mimetype="image/svg+xml")
    # Short-lived caching (#58): embeds and image proxies reuse the badge for a
    # few minutes, and the ETag lets them revalidate with a 304 afterwards. The
    # tag is a hash of the SVG, so a new download changes it.
    resp.cache_control.public = True
    resp.cache_control.max_age = BADGE_MAX_AGE
    resp.add_etag()
    return resp.make_conditional(request)


@dataset_bp.route("/dataset/unsynchronized/<int:dataset_id>/", methods=["GET"])
@login_required
def get_unsynchronized_dataset(dataset_id):

    # Get dataset
    dataset = dataset_service.get_unsynchronized_dataset(current_user.id, dataset_id)

    if not dataset:
        abort(404)

    counts = dataset_counter_service.counts(dataset.id)
    return render_template(
        "dataset/view_dataset.html",
        dataset=dataset,
        counts=counts,
        blocks=blocks_for(dataset.type),
    )
