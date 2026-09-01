from flask import jsonify, request

from app.routes import api_bp
from app.services.category_service import CategoryService, CategoryServiceError
from app.auth import login_required, roles_required

category_service = CategoryService()


@api_bp.get("/categories")
@login_required
def list_categories():
    return jsonify(category_service.list_categories())


@api_bp.get("/categories/search")
def search_categories():
    query = (request.args.get("query") or "").strip()
    if not query:
        return jsonify({"error": "Query is required"}), 400
    return jsonify(category_service.search_categories(query))


@api_bp.get("/categories/<category_id>")
def get_category(category_id: str):
    try:
        return jsonify(category_service.get_category(category_id))
    except CategoryServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.post("/categories")
def create_category():
    try:
        category = category_service.create_category(request.get_json(silent=True) or {})
        return jsonify(category), 201
    except CategoryServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.put("/categories/<category_id>")
def update_category(category_id: str):
    try:
        category = category_service.update_category(
            category_id, request.get_json(silent=True) or {}
        )
        return jsonify(category)
    except CategoryServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.delete("/categories/<category_id>")
def delete_category(category_id: str):
    try:
        category_service.delete_category(category_id)
        return "", 204
    except CategoryServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code
