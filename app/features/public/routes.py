import logging
import os

from flask import jsonify, render_template
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.features.dataset.services import DataSetService
from app.features.featuremodel.services import FeatureModelService
from app.features.public import public_bp

logger = logging.getLogger(__name__)

dataset_service = DataSetService()
feature_model_service = FeatureModelService()


@public_bp.route("/")
def index():
    logger.info("Access index")
    return render_template(
        "public/index.html",
        datasets=dataset_service.latest_publications(),
        datasets_counter=dataset_service.count_published(),
        workflows_counter=dataset_service.count_workflows(),
        feature_models_counter=feature_model_service.count_feature_models(),
        total_dataset_downloads=dataset_service.total_dataset_downloads(),
        total_feature_model_downloads=feature_model_service.total_feature_model_downloads(),
        total_dataset_views=dataset_service.total_dataset_views(),
        total_feature_model_views=feature_model_service.total_feature_model_views(),
    )


@public_bp.route("/health")
def health():
    """Liveness and readiness probe for deployments and the smoke test.

    Answers with the deployed commit, which Render exposes as
    ``RENDER_GIT_COMMIT`` (``null`` elsewhere), so CD can tell when a new
    deploy is live, and with a ``SELECT 1`` against the database. A database
    that does not answer turns the response into a 503. No template, no
    session and no login: the probe must stay cheap and public.
    """
    try:
        db.session.execute(text("SELECT 1"))
        db_status = "ok"
    except SQLAlchemyError:
        # The session is discarded at request teardown; no rollback here, as
        # it could raise again on the same dead connection.
        logger.exception("Health check: the database did not answer")
        db_status = "error"

    healthy = db_status == "ok"
    response = jsonify(
        {
            "status": "ok" if healthy else "error",
            "commit": os.getenv("RENDER_GIT_COMMIT") or None,
            "db": db_status,
        }
    )
    response.status_code = 200 if healthy else 503
    response.headers["Cache-Control"] = "no-store"
    return response
