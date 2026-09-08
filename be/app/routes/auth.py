from flask import g, jsonify, request

from app.auth import _extract_token, login_required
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


@api_bp.post("/auth/signup")
def signup():
    try:
        result = user_service.signup(request.get_json(silent=True) or {})
        return jsonify(result), 201
    except UserServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.post("/auth/logout")
@login_required
def logout():
    try:
        user_service.logout(_extract_token())
        return "", 204
    except UserServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.post("/auth/change-password")
@login_required
def change_password():
    try:
        return jsonify(
            user_service.change_password(g.current_user.id, 
            request.get_json(silent=True) or {})
        ),200
    except UserServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.post("/auth/forgot-password")
def forgot_password():
    try:
        response = user_service.forgot_password(request.get_json(silent=True) or {})
        return jsonify(response), 200
    except UserServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.post("/auth/reset-password")
def reset_password():
    try:
        response = user_service.reset_password(request.get_json(silent=True) or {})
        return jsonify(response), 200
    except UserServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code

@api_bp.post("/auth/google")
def google_login():
    try:
        return jsonify(user_service.login_with_google(request.get_json(silent=True) or {}))
    except UserServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code