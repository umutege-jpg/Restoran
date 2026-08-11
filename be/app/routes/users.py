from flask import jsonify, request

from app.routes import api_bp
from app.services.user_service import UserService, UserServiceError

user_service = UserService()


@api_bp.get("/users")
def list_users():
    return jsonify(user_service.list_users())


@api_bp.get("/users/<user_id>")
def get_user(user_id: str):
    try:
        return jsonify(user_service.get_user(user_id))
    except UserServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.post("/users")
def create_user():
    try:
        user = user_service.create_user(request.get_json(silent=True) or {})
        return jsonify(user), 201
    except UserServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.put("/users/<user_id>")
def update_user(user_id: str):
    try:
        user = user_service.update_user(user_id, request.get_json(silent=True) or {})
        return jsonify(user)
    except UserServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.delete("/users/<user_id>")
def delete_user(user_id: str):
    try:
        user_service.delete_user(user_id)
        return "", 204
    except UserServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code
