from flask import jsonify, request

from app.routes import api_bp
from app.services.order_service import OrderService, OrderServiceError

order_service = OrderService()




@api_bp.post("/orders/<order_id>/pay")
def pay_order(order_id: str):
    try:
        return jsonify(order_service.pay_order(order_id))
    except OrderServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.post("/orders/<order_id>/cancel")
def cancel_order(order_id: str):
    try:
        return jsonify(order_service.cancel_order(order_id))
    except OrderServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code




@api_bp.get("/orders")
def list_orders():
    return jsonify(order_service.list_orders())


@api_bp.get("/orders/search")
def search_orders():
    query = (request.args.get("query") or "").strip()
    if not query:
        return jsonify({"error": "Query is required"}), 400
    return jsonify(order_service.search_orders(query))


@api_bp.get("/orders/user/<user_id>")
def get_orders_by_user_id(user_id: str):
    try:
        return jsonify(order_service.get_orders_by_user_id(user_id))
    except OrderServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.get("/orders/table/<table_id>")
def get_orders_by_table_id(table_id: str):
    try:
        return jsonify(order_service.get_orders_by_table_id(table_id))
    except OrderServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.get("/orders/status/<status>")
def get_orders_by_status(status: str):
    return jsonify(order_service.get_orders_by_status(status))


@api_bp.get("/orders/date/<date>")
def get_orders_by_date(date: str):
    try:
        return jsonify(order_service.get_orders_by_date(date))
    except OrderServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.get("/orders/<order_id>")
def get_order(order_id: str):
    try:
        return jsonify(order_service.get_order(order_id))
    except OrderServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.post("/orders")
def create_order():
    try:
        order = order_service.create_order(request.get_json(silent=True) or {})
        return jsonify(order), 201
    except OrderServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.put("/orders/<order_id>")
def update_order(order_id: str):
    try:
        order = order_service.update_order(
            order_id, request.get_json(silent=True) or {}
        )
        return jsonify(order)
    except OrderServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code


@api_bp.delete("/orders/<order_id>")
def delete_order(order_id: str):
    try:
        order_service.delete_order(order_id)
        return "", 204
    except OrderServiceError as extra:
        return jsonify({"error": extra.message}), extra.status_code
