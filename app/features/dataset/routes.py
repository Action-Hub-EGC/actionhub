import logging
import uuid

from flask import (
    Response,
    abort,
    flash,
    jsonify,
    make_response,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.features.dataset import dataset_bp
from app.features.dataset.badge import build_badge_svg
from app.features.dataset.blocks import blocks_for
from app.features.dataset.forms import (
    DataSetForm,
    DiscardNewVersionForm,
    NewVersionForm,
    PublishNewVersionForm,
    RemoveVersionFileForm,
    ReplaceVersionFileForm,
    VersionFileForm,
)
from app.features.dataset.models import BaseDataset
from app.features.dataset.services import (
    DataSetService,
    DOIMappingService,
    DOIResolutionService,
    DSDownloadRecordService,
    DSViewRecordService,
)
from app.features.dataset.versioning import NewVersionService, VersionError, VersionPublicationError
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


def _owned_dataset(dataset_id: int):
    """Dataset of the current user, or 403 for everyone else (#39)."""
    dataset = db.session.get(BaseDataset, dataset_id)
    if dataset is None:
        abort(404)
    if dataset.user_id != current_user.id:
        abort(403)
    return dataset


def _published_dataset(dataset_id: int):
    dataset = _owned_dataset(dataset_id)
    if dataset.latest_published_dataset_version() is None:
        abort(404)
    return dataset


def _flash_version_error(exc):
    flash(str(exc), "danger")
    for issue in getattr(exc, "issues", []):
        flash(str(issue), "warning")


def _open_draft(dataset):
    service = NewVersionService()
    draft = service.draft_for(dataset)
    if draft is None:
        flash("There is no open draft for this dataset.", "warning")
        return None, service
    return draft, service


@dataset_bp.route("/dataset/<int:dataset_id>/new-version", methods=["GET"])
@login_required
def new_version(dataset_id):
    """Owner-only editor for the next major version (#39)."""
    dataset = _published_dataset(dataset_id)
    service = NewVersionService()
    draft = service.draft_for(dataset)
    form = NewVersionForm()
    if draft is not None:
        form.change_note.data = draft.change_note or ""
    return render_template(
        "dataset/new_version.html",
        dataset=dataset,
        latest=dataset.latest_published_dataset_version(),
        draft=draft,
        form=form,
        add_form=VersionFileForm(),
        replace_form=ReplaceVersionFileForm(),
        remove_form=RemoveVersionFileForm(),
        publish_form=PublishNewVersionForm(),
        discard_form=DiscardNewVersionForm(),
    )


@dataset_bp.route("/dataset/<int:dataset_id>/new-version/start", methods=["POST"])
@login_required
def start_new_version(dataset_id):
    dataset = _published_dataset(dataset_id)
    service = NewVersionService()
    if service.draft_for(dataset) is not None:
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    form = NewVersionForm()
    if not form.validate_on_submit():
        flash("The change note could not be saved.", "danger")
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    try:
        service.start(dataset, change_note=form.change_note.data or None)
    except VersionError as exc:
        _flash_version_error(exc)
    else:
        flash(f"Draft version {dataset.latest_dataset_version().number} opened.", "success")
    return redirect(url_for("dataset.new_version", dataset_id=dataset.id))


@dataset_bp.route("/dataset/<int:dataset_id>/new-version/note", methods=["POST"])
@login_required
def save_new_version_note(dataset_id):
    dataset = _published_dataset(dataset_id)
    draft, _ = _open_draft(dataset)
    if draft is None:
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    form = NewVersionForm()
    if not form.validate_on_submit():
        flash("The change note could not be saved.", "danger")
    else:
        draft.change_note = form.change_note.data or None
        db.session.commit()
        flash("Change note saved.", "success")
    return redirect(url_for("dataset.new_version", dataset_id=dataset.id))


@dataset_bp.route("/dataset/<int:dataset_id>/new-version/files/add", methods=["POST"])
@login_required
def add_new_version_file(dataset_id):
    dataset = _published_dataset(dataset_id)
    draft, service = _open_draft(dataset)
    if draft is None:
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    form = VersionFileForm()
    if not form.validate_on_submit() or not form.file.data or not form.file.data.filename:
        flash("Choose a file to add.", "danger")
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    name = (form.name.data or "").strip() or form.file.data.filename
    try:
        service.add_file(draft, name, form.file.data.read(), title=form.title.data or None)
    except VersionError as exc:
        _flash_version_error(exc)
    else:
        flash(f"{name} added to the draft.", "success")
    return redirect(url_for("dataset.new_version", dataset_id=dataset.id))


@dataset_bp.route("/dataset/<int:dataset_id>/new-version/files/replace", methods=["POST"])
@login_required
def replace_new_version_file(dataset_id):
    dataset = _published_dataset(dataset_id)
    draft, service = _open_draft(dataset)
    if draft is None:
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    form = ReplaceVersionFileForm()
    if not form.validate_on_submit() or not form.file.data or not form.file.data.filename:
        flash("Choose a replacement file.", "danger")
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    try:
        service.replace_file(draft, form.name.data, form.file.data.read())
    except VersionError as exc:
        _flash_version_error(exc)
    else:
        flash(f"{form.name.data} replaced in the draft.", "success")
    return redirect(url_for("dataset.new_version", dataset_id=dataset.id))


@dataset_bp.route("/dataset/<int:dataset_id>/new-version/files/remove", methods=["POST"])
@login_required
def remove_new_version_file(dataset_id):
    dataset = _published_dataset(dataset_id)
    draft, service = _open_draft(dataset)
    if draft is None:
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    form = RemoveVersionFileForm()
    if not form.validate_on_submit():
        flash("The file could not be removed.", "danger")
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    try:
        service.remove_file(draft, form.name.data)
    except VersionError as exc:
        _flash_version_error(exc)
    else:
        flash(f"{form.name.data} removed from the draft.", "success")
    return redirect(url_for("dataset.new_version", dataset_id=dataset.id))


@dataset_bp.route("/dataset/<int:dataset_id>/new-version/publish", methods=["POST"])
@login_required
def publish_new_version(dataset_id):
    dataset = _published_dataset(dataset_id)
    draft, service = _open_draft(dataset)
    if draft is None:
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    form = PublishNewVersionForm()
    if not form.validate_on_submit():
        flash("The version could not be published.", "danger")
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    try:
        doi = service.publish(draft)
    except (VersionError, VersionPublicationError) as exc:
        _flash_version_error(exc)
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    flash(f"Version {draft.number} published with DOI {doi}.", "success")
    return redirect(url_for("dataset.subdomain_index", doi=doi))


@dataset_bp.route("/dataset/<int:dataset_id>/new-version/discard", methods=["POST"])
@login_required
def discard_new_version(dataset_id):
    dataset = _published_dataset(dataset_id)
    draft, service = _open_draft(dataset)
    if draft is None:
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    form = DiscardNewVersionForm()
    if not form.validate_on_submit():
        flash("The draft could not be discarded.", "danger")
        return redirect(url_for("dataset.new_version", dataset_id=dataset.id))

    number = draft.number
    service.discard(draft)
    flash(f"Draft version {number} discarded.", "success")
    return redirect(url_for("dataset.subdomain_index", doi=dataset.ds_meta_data.dataset_doi))


@dataset_bp.route("/dataset/download/<int:dataset_id>", methods=["GET"])
@dataset_bp.route("/dataset/download/<int:dataset_id>/v/<int:version_number>", methods=["GET"])
def download_dataset(dataset_id, version_number=None):
    dataset = dataset_service.get_or_404(dataset_id)
    try:
        version, is_older = dataset.resolve_download_version(version_number)
    except LookupError:
        abort(404)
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
            # Owner-only action: continue an open draft or start a new version.
            open_draft=NewVersionService().draft_for(dataset),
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
    # Grade of the version this DOI names; None for UVL and ungraded workflows (#59).
    grade = dataset.security_grade(resolved.version)
    svg = build_badge_svg(title=dataset.ds_meta_data.title, doi=doi, downloads=downloads, grade=grade)
    resp = Response(svg, mimetype="image/svg+xml")
    # Short-lived caching (#58): embeds and image proxies reuse the badge for a
    # few minutes, and the ETag lets them revalidate with a 304 afterwards. The
    # tag is a hash of the SVG, so a new download or a new grade changes it.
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
