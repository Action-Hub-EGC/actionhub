from flask_restful import Resource
from splent_framework.resources.generic_resource import create_resource
from splent_framework.serialisers.serializer import Serializer

from app import db
from app.features.dataset.models import BaseDataset
from app.features.metrics.services import DatasetCounterService

file_fields = {"file_id": "id", "file_name": "name", "size": "get_formatted_size"}
file_serializer = Serializer(file_fields)

dataset_fields = {
    "dataset_id": "id",
    "created": "created_at",
    "name": "name",
    "doi": "get_public_doi",
    "files": "files",
}

dataset_serializer = Serializer(dataset_fields, related_serializers={"files": file_serializer})

_DataSetResource = create_resource(BaseDataset, dataset_serializer)


class DataSetResource(_DataSetResource):
    """Keep the historical API name while the model is split by type.

    ``BaseDataset`` is queried so the listing serves both UVL and workflow
    datasets with the same serializer.
    """

    def __init__(self):
        super().__init__()
        self.model_name = "DataSet"

    def get(self, id: int | None = None) -> tuple:
        """Add each dataset's ``counts`` (#67), in one batch for the whole list."""
        body, status = super().get(id)
        if status != 200:
            return body, status

        items = body["items"] if id is None else [body]
        counts = DatasetCounterService().counts_for_many(item["dataset_id"] for item in items)
        for item in items:
            item["counts"] = counts[item["dataset_id"]]
        return body, status

    def post(self) -> tuple:
        """The public API is read-only; uploads go through the HTML forms."""
        return {"message": "Method not allowed"}, 405

    def put(self, id: int) -> tuple:
        return {"message": "Method not allowed"}, 405

    def delete(self, id: int) -> tuple:
        return {"message": "Method not allowed"}, 405


class DataSetStatsResource(Resource):
    """``GET /api/v1/datasets/<id>/stats``: totals and monthly downloads and views (#70).

    It serves every dataset type, UVL and workflow, because the counters are
    kept per ``BaseDataset``.
    """

    def get(self, id: int) -> tuple:
        dataset = db.session.get(BaseDataset, id)
        if dataset is None:
            return {"message": "Dataset not found"}, 404
        return DatasetCounterService().stats(dataset.id, dataset.created_at), 200


def init_blueprint_api(api):
    """Function to register resources with the provided Flask-RESTful Api instance."""
    api.add_resource(DataSetResource, "/api/v1/datasets/", endpoint="datasets")
    api.add_resource(DataSetResource, "/api/v1/datasets/<int:id>", endpoint="dataset")
    api.add_resource(DataSetStatsResource, "/api/v1/datasets/<int:id>/stats", endpoint="dataset_stats")
