"""Connection pool options: kept alive always, sized only when the environment says so."""

import pytest
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from app import _apply_engine_options

pytestmark = pytest.mark.unit

MYSQL = "mysql+pymysql://uvlhub_user:uvlhub_password@db.example:3306/uvlhubdb"


@pytest.fixture(autouse=True)
def _no_pool_variables(monkeypatch):
    monkeypatch.delenv("DB_POOL_SIZE", raising=False)
    monkeypatch.delenv("DB_MAX_OVERFLOW", raising=False)


def _app_with(uri, **engine_options):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = uri
    if engine_options:
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = engine_options
    return app


def test_connections_are_checked_and_recycled_before_the_server_drops_them():
    app = _app_with(MYSQL)
    _apply_engine_options(app)
    options = app.config["SQLALCHEMY_ENGINE_OPTIONS"]
    assert options["pool_pre_ping"] is True
    assert options["pool_recycle"] == 280


def test_without_variables_the_pool_keeps_sqlalchemy_sizes():
    app = _app_with(MYSQL)
    _apply_engine_options(app)
    options = app.config["SQLALCHEMY_ENGINE_OPTIONS"]
    assert "pool_size" not in options
    assert "max_overflow" not in options


def test_pool_size_and_overflow_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("DB_POOL_SIZE", "2")
    monkeypatch.setenv("DB_MAX_OVERFLOW", "1")
    app = _app_with(MYSQL)
    _apply_engine_options(app)
    options = app.config["SQLALCHEMY_ENGINE_OPTIONS"]
    assert options["pool_size"] == 2
    assert options["max_overflow"] == 1


def test_empty_variables_are_ignored(monkeypatch):
    monkeypatch.setenv("DB_POOL_SIZE", "")
    monkeypatch.setenv("DB_MAX_OVERFLOW", " ")
    app = _app_with(MYSQL)
    _apply_engine_options(app)
    options = app.config["SQLALCHEMY_ENGINE_OPTIONS"]
    assert "pool_size" not in options
    assert "max_overflow" not in options


@pytest.mark.parametrize(
    "name, value",
    [
        ("DB_POOL_SIZE", "two"),
        ("DB_POOL_SIZE", "0"),
        ("DB_POOL_SIZE", "-1"),
        ("DB_MAX_OVERFLOW", "one"),
        ("DB_MAX_OVERFLOW", "-1"),
    ],
)
def test_invalid_sizes_are_reported(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(RuntimeError, match=name):
        _apply_engine_options(_app_with(MYSQL))


def test_zero_overflow_is_allowed(monkeypatch):
    monkeypatch.setenv("DB_MAX_OVERFLOW", "0")
    app = _app_with(MYSQL)
    _apply_engine_options(app)
    assert app.config["SQLALCHEMY_ENGINE_OPTIONS"]["max_overflow"] == 0


def test_options_already_configured_are_kept():
    app = _app_with(MYSQL, pool_recycle=60, echo=True)
    _apply_engine_options(app)
    options = app.config["SQLALCHEMY_ENGINE_OPTIONS"]
    assert options["pool_recycle"] == 60
    assert options["echo"] is True
    assert options["pool_pre_ping"] is True


def test_sqlite_is_left_alone(monkeypatch):
    monkeypatch.setenv("DB_POOL_SIZE", "2")
    app = _app_with("sqlite:///:memory:")
    _apply_engine_options(app)
    assert "SQLALCHEMY_ENGINE_OPTIONS" not in app.config


def test_flask_sqlalchemy_builds_the_engine_with_these_options(monkeypatch):
    """The options reach the engine. Creating it opens no connection."""
    monkeypatch.setenv("DB_POOL_SIZE", "2")
    monkeypatch.setenv("DB_MAX_OVERFLOW", "1")
    app = _app_with(MYSQL)
    _apply_engine_options(app)
    extension = SQLAlchemy()
    extension.init_app(app)

    with app.app_context():
        engine = extension.engine
        assert engine.pool.size() == 2
        assert engine.pool._max_overflow == 1
        assert engine.pool._pre_ping is True
        assert engine.pool._recycle == 280
        engine.dispose()
