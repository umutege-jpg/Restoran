from flask import jsonify

from app.routes import api_bp


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok"})
