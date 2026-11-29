"""Workflow dataset type.

``WorkflowDataset`` is a single-table-inheritance subclass of ``BaseDataset``:
its columns live in ``data_set`` and the discriminator is ``type='workflow'``.
``WorkflowVersion`` is a separate table because a workflow can have many
versions and each version owns its manifest, workflow YAML and package files.
"""

import json
from datetime import datetime

from ruamel.yaml.error import YAMLError

from app import db
from app.features.dataset.models import BaseDataset
from app.features.workflow.security import L4SecurityEvaluator, SecurityEvaluationError


class ValidationStatus:
    """Values stored in ``WorkflowDataset.validation_status``."""

    DRAFT = "draft"
    VALIDATED = "validated"
    FAILED = "failed"
    PUBLISHED = "published"


class WorkflowDataset(BaseDataset):
    """A GitHub Actions workflow published in ActionHub."""

    __mapper_args__ = {"polymorphic_identity": "workflow"}

    manifest_json = db.Column(db.Text)
    validation_status = db.Column(db.String(20), nullable=False, default="draft")
    security_score = db.Column(db.Integer)
    grade = db.Column(db.String(1))
    actionlint_version = db.Column(db.String(40))
    package_format = db.Column(db.String(20))

    versions = db.relationship("WorkflowVersion", backref="workflow_dataset", lazy=True, cascade="all, delete")

    def files(self):
        """Files of the current version (latest published, else latest draft)."""
        latest = self.latest_version()
        return list(latest.files) if latest else []

    def latest_version(self):
        """Content of the current dataset version (#38).

        With a draft of the next version open, visitors still see the latest
        published one. Rows created before #36 have no dataset version and fall
        back to the newest by creation date.
        """
        current = self.current_dataset_version()
        if current is not None and current.workflow_version is not None:
            return current.workflow_version
        return max(self.versions, key=lambda version: version.created_at, default=None)

    def workflow_metadata(self):
        """Metadata of the latest version, for listings and the detail page."""
        latest = self.latest_version()
        return latest.workflow_metadata if latest else None

    def has_security_warning(self) -> bool:
        """Return True when the stored L4 grade is below C (D, E or F)."""
        return self.grade in {"D", "E", "F"}

    def security_grade(self, version=None):
        """A-F grade of the dataset ``version`` a DOI names, for the badge (#59).

        Only the grade of the latest published version is stored (``grade``,
        the one the dataset page shows), so it is used for that version, for
        the concept DOI and for datasets without versions (``version=None``).

        An older version is evaluated again from its own workflow YAML. It gets
        the L4 rules in force today, not those of the day it was published, so
        its grade can differ from the one it had then if the rules changed.
        Returns ``None``, and the badge shows no grade, when there is no YAML
        or it cannot be evaluated.
        """
        latest = self.latest_published_dataset_version()
        if version is None or latest is None or version.id == latest.id:
            return self.grade
        workflow_version = version.workflow_version
        if workflow_version is None:
            return None
        try:
            return L4SecurityEvaluator().evaluate_text(workflow_version.workflow_yaml).grade
        except (SecurityEvaluationError, YAMLError):
            return None


class WorkflowVersion(db.Model):
    """One published version of a workflow package."""

    __tablename__ = "workflow_version"
    __table_args__ = (db.UniqueConstraint("dataset_version_id", name="uq_workflow_version_dataset_version"),)

    id = db.Column(db.Integer, primary_key=True)
    workflow_dataset_id = db.Column(db.Integer, db.ForeignKey("data_set.id"), nullable=False)
    # Common version of the workflow dataset (#36). One WorkflowVersion is the
    # content of one DatasetVersion; NULL only on rows created before #36.
    dataset_version_id = db.Column(
        db.Integer,
        db.ForeignKey("dataset_version.id", name="fk_workflow_version_dataset_version"),
        nullable=True,
    )
    manifest_json = db.Column(db.Text, nullable=False)
    workflow_yaml = db.Column(db.Text, nullable=False)
    metadata_json = db.Column(db.Text)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    files = db.relationship("Hubfile", backref="workflow_version", lazy=True, cascade="all, delete")

    @property
    def workflow_metadata(self):
        """Extracted metadata (#17) as a dict, or ``None`` if not extracted yet."""
        return json.loads(self.metadata_json) if self.metadata_json else None

    @property
    def security_grade(self):
        """L4 grade of this version's YAML, computed from the file itself (#42).

        ``WorkflowDataset.grade`` stores only the current version's grade; the
        history must not label an older version with the newest grade.
        """
        from ruamel.yaml.error import YAMLError

        from app.features.workflow.security import L4SecurityEvaluator, SecurityEvaluationError

        try:
            return L4SecurityEvaluator().evaluate_text(self.workflow_yaml).grade
        except (SecurityEvaluationError, YAMLError, TypeError):
            return None

    def __repr__(self):
        return f"WorkflowVersion<{self.id}>"
