import os

from dotenv import load_dotenv
from flask import Flask
from flask_migrate import Migrate
from splent_framework.configuration.configuration import get_app_version
from splent_framework.db import db
from splent_framework.managers.config_manager import ConfigManager
from splent_framework.managers.error_handler_manager import ErrorHandlerManager
from splent_framework.managers.jinja_manager import JinjaManager
from splent_framework.managers.logging_manager import LoggingManager
from splent_framework.nav.nav_registry import get_nav_items
from sqlalchemy.engine import make_url

from app.feature_loader import register_features

load_dotenv()

# Re-export the framework's SQLAlchemy singleton so feature modules can keep
# doing ``from app import db`` and end up bound to the same instance that
# splent_framework's BaseSeeder / BaseRepository operate on. Two separate
# SQLAlchemy() objects would break ``init_app`` registration in ways that
# only show up at first query time ("app not registered with this instance").
__all__ = ["db", "create_app"]

migrate = Migrate()


def create_app(config_name: str = "development") -> Flask:
    app = Flask(__name__)

    ConfigManager(app).load_config(config_name=config_name)
    _apply_database_port(app)
    _apply_engine_options(app)
    # Public address of the site, used to build absolute links (dataset DOI
    # URLs, embeddable badges). Set PREFERRED_URL_SCHEME=https behind TLS.
    app.config["DOMAIN"] = os.getenv("DOMAIN", "localhost")
    app.config["PREFERRED_URL_SCHEME"] = os.getenv("PREFERRED_URL_SCHEME", "http")
    db.init_app(app)
    migrate.init_app(app, db)

    env = "prod" if config_name == "production" else "dev"
    register_features(app, env=env)
    LoggingManager(app).setup_logging()
    ErrorHandlerManager(app).register_error_handlers()
    _setup_jinja_globals(app)

    return app


def _apply_database_port(app: Flask) -> None:
    """Honour ``MARIADB_PORT`` in the SQLAlchemy URI.

    splent_framework's default configuration builds ``SQLALCHEMY_DATABASE_URI``
    from the ``MARIADB_*`` variables but hardcodes port 3306. A database that
    listens elsewhere, such as the one filess.io provides for the Render
    deployment, is then reachable by ``scripts/wait-for-db.sh`` and the
    entrypoints, which pass ``-P $MARIADB_PORT``, and unreachable by the
    application, which fails at ``flask db upgrade`` with ``Can't connect to
    MySQL server on '<host>' ([Errno 111] Connection refused)``. Rewrite the
    port here so every command reads the same variable. Only a MySQL/MariaDB
    URI with a host is touched: the variable means nothing to SQLite.
    """
    port = os.getenv("MARIADB_PORT")
    uri = app.config.get("SQLALCHEMY_DATABASE_URI")
    if not port or not uri:
        return
    url = make_url(uri)
    if not url.host or not url.drivername.startswith("mysql"):
        return
    try:
        port_number = int(port)
    except ValueError as exc:
        raise RuntimeError(f"MARIADB_PORT must be an integer, got {port!r}") from exc
    app.config["SQLALCHEMY_DATABASE_URI"] = url.set(port=port_number).render_as_string(hide_password=False)


# Seconds after which a pooled connection is replaced, below the idle timeout of
# hosted databases such as filess.io, which close connections left idle.
POOL_RECYCLE_SECONDS = 280


def _apply_engine_options(app: Flask) -> None:
    """Keep pooled connections alive and, when asked, cap how many there are.

    ``pool_pre_ping`` tests a connection before handing it out and
    ``pool_recycle`` replaces it after ``POOL_RECYCLE_SECONDS``. A hosted
    database that drops idle connections, like the filess.io one staging
    uses, otherwise fails the first query after a quiet spell with "MySQL
    server has gone away".

    ``DB_POOL_SIZE`` and ``DB_MAX_OVERFLOW`` size the pool of each process for
    plans with a low ``max_user_connections`` (5 on filess.io). Unset, the
    SQLAlchemy defaults (5 + 10 overflow) stay, so local and CI runs do not
    change. Options already in ``SQLALCHEMY_ENGINE_OPTIONS`` win. As with the
    port, only a MySQL/MariaDB URI is touched: SQLite has no such pool.
    """
    uri = app.config.get("SQLALCHEMY_DATABASE_URI")
    if not uri or not make_url(uri).drivername.startswith("mysql"):
        return
    options = dict(app.config.get("SQLALCHEMY_ENGINE_OPTIONS") or {})
    options.setdefault("pool_pre_ping", True)
    options.setdefault("pool_recycle", POOL_RECYCLE_SECONDS)
    # pool_size 0 would mean "no limit" to SQLAlchemy, the opposite of the intent.
    for variable, option, minimum in (("DB_POOL_SIZE", "pool_size", 1), ("DB_MAX_OVERFLOW", "max_overflow", 0)):
        value = (os.getenv(variable) or "").strip()
        if not value:
            continue
        try:
            number = int(value)
        except ValueError as exc:
            raise RuntimeError(f"{variable} must be an integer, got {value!r}") from exc
        if number < minimum:
            raise RuntimeError(f"{variable} must be at least {minimum}, got {number}")
        options[option] = number
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = options


def _setup_jinja_globals(app: Flask) -> None:
    """Wire the framework's Jinja layer, plus the product-level context.

    JinjaManager installs ``get_assets`` and ``get_template_hooks`` as globals
    and runs the base context through ``build_jinja_context``, so any feature
    that appends a context processor gets merged in for free.

    ``get_nav_items`` is registered here rather than by the framework: the
    nav registry is written for a theme to consume, and this application is
    its own theme.
    """
    JinjaManager(
        app,
        context={
            "FLASK_APP_NAME": os.getenv("FLASK_APP_NAME"),
            "FLASK_ENV": os.getenv("FLASK_ENV"),
            "DOMAIN": app.config["DOMAIN"],
            "APP_VERSION": get_app_version(),
        },
    )
    app.jinja_env.globals["get_nav_items"] = get_nav_items
    # Optional features (flamapy is absent in some test environments) can be
    # hidden instead of making every template fail at url_for().
    app.jinja_env.globals["endpoint_registered"] = lambda endpoint: endpoint in app.view_functions


app = create_app(os.getenv("FLASK_ENV", "development"))
