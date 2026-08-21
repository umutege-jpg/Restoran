from flask import jsonify, request

from app.routes import api_bp
from app.services.product_service import ProductService, ProductServiceError

product_service = ProductService()


@api_bp.get("/products")
def list_products():
    category_id = (request.args.get("category_id") or "").strip()
    try:
        if category_id:
            return jsonify(product_service.list_products_by_category(category_id))
        return jsonify(product_service.list_products())
    except ProductServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.get("/products/search")
def search_products():
    query = (request.args.get("query") or "").strip()
    if not query:
        return jsonify({"error": "Query is required"}), 400
    return jsonify(product_service.search_products(query))


@api_bp.get("/products/<product_id>")
def get_product(product_id: str):
    try:
        return jsonify(product_service.get_product(product_id))
    except ProductServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.post("/products")
def create_product():
    try:
        product = product_service.create_product(request.get_json(silent=True) or {})
        return jsonify(product), 201
    except ProductServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.put("/products/<product_id>")
def update_product(product_id: str):
    try:
        product = product_service.update_product(
            product_id, request.get_json(silent=True) or {}
        )
        return jsonify(product)
    except ProductServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.delete("/products/<product_id>")
def delete_product(product_id: str):
    try:
        product_service.delete_product(product_id)
        return "", 204
    except ProductServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code
