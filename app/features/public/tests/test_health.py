"""HTTP tests for /health, the endpoint deployments and the smoke test probe."""

import pytest
from sqlalchemy.exc import OperationalError

from app import db

pytestmark = pytest.mark.integration


def test_health_reports_ok_when_the_database_answers(test_client):
    response = test_client.get("/health")

    assert response.status_code == 200
    assert response.is_json
    body = response.get_json()
    assert body["status"] == "ok"
    assert body["db"] == "ok"


def test_health_reports_the_deployed_commit(test_client, monkeypatch):
    sha = "0123456789abcdef0123456789abcdef01234567"
    monkeypatch.setenv("RENDER_GIT_COMMIT", sha)

    body = test_client.get("/health").get_json()

    assert body["commit"] == sha


def test_health_reports_a_null_commit_outside_render(test_client, monkeypatch):
    monkeypatch.delenv("RENDER_GIT_COMMIT", raising=False)

    body = test_client.get("/health").get_json()

    assert "commit" in body
    assert body["commit"] is None


def test_health_returns_503_when_the_database_is_down(test_client, monkeypatch):
    def unreachable(*_args, **_kwargs):
        raise OperationalError("SELECT 1", {}, Exception("Can't connect to MySQL server"))

    monkeypatch.setattr(db.session, "execute", unreachable)

    response = test_client.get("/health")

    assert response.status_code == 503
    body = response.get_json()
    assert body["status"] == "error"
    assert body["db"] == "error"
    assert "commit" in body


def test_health_is_public_and_not_cached(test_client):
    response = test_client.get("/health", follow_redirects=False)

    assert response.status_code == 200
    assert "no-store" in response.headers.get("Cache-Control", "")


def test_health_does_not_set_a_session_cookie(test_client):
    response = test_client.get("/health")

    assert "Set-Cookie" not in response.headers
