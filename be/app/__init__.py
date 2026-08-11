from flask import Flask
from flask_cors import CORS

from app.config import config_by_name
from app.db import init_db


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)

    env = config_name or "default"
    app.config.from_object(config_by_name[env])

    CORS(app)
    init_db(app.config["MONGO_URI"], app.config["MONGO_DB_NAME"])

    from app.routes import api_bp

    app.register_blueprint(api_bp, url_prefix="/api")

    return app
