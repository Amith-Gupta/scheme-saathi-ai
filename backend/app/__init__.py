"""Flask application factory for Scheme Saathi AI."""

from flask import Flask
from flask_cors import CORS

from .config import Config
from .db import close_db, init_db
from .routes import api_bp


def create_app(test_config=None) -> Flask:
    """Create and configure the Flask app, CORS, SQLite DB, and blueprints."""
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    init_db(app.config["DATABASE_PATH"])
    app.teardown_appcontext(close_db)
    app.register_blueprint(api_bp)

    return app

