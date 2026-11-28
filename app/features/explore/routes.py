from flask import jsonify, render_template, request

from app.features.dataset.models import PublicationType
from app.features.explore import explore_bp
from app.features.explore.filters import filters_for
from app.features.explore.forms import ExploreForm
from app.features.explore.services import ExploreService
from app.features.metrics.services import DatasetCounterService

explore_service = ExploreService()
dataset_counter_service = DatasetCounterService()


@explore_bp.route("/explore", methods=["GET"])
def index():
    return render_template(
        "explore/index.html",
        form=ExploreForm(),
        query=request.args.get("query", ""),
        author=request.args.get("author", ""),
        start_date=request.args.get("start_date", ""),
        end_date=request.args.get("end_date", ""),
        tags=request.args.get("tags", ""),
        dataset_type=request.args.get("dataset_type", "any"),
        publication_type=request.args.get("publication_type", "any"),
        sorting=request.args.get("sorting", "newest"),
        publication_types=[(item.value, item.name.replace("_", " ").title()) for item in PublicationType],
        explore_filters=filters_for(None),
    )


@explore_bp.route("/explore", methods=["POST"])
def search():
    datasets = explore_service.filter(**(request.get_json(silent=True) or {}))
    # One pair of queries for the whole page, not two per result.
    counts = dataset_counter_service.counts_for_many(dataset.id for dataset in datasets)
    return jsonify([{**dataset.to_dict(), "counts": counts[dataset.id]} for dataset in datasets])
