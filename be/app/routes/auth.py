from flask import g, jsonify, request

from app.auth import login_required
from app.routes import api_bp
from app.services.user_service import UserService, UserServiceError

user_service = UserService()


@api_bp.post("/auth/login")
def login():
    try:
        return jsonify(user_service.login(request.get_json(silent=True) or {}))
    except UserServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.get("/auth/me")
@login_required
def me():
    return jsonify(g.current_user.to_dict())