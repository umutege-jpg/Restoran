from flask import Blueprint

api_bp = Blueprint("api", __name__)

from app.routes import health, users, category, product, table, order, auth  # noqa: E402, F401
