

from flask import jsonify, request
from Restoran.be.app.routes import api_bp
from Restoran.be.app.services.order_service import OrderService


order_service = OrderService()

@api_bp.get("/orders")
def list_orders():
    return jsonify(order_service.list_orders())

@api_bp.get("/orders/<order_id>")
def get_order(order_id: str):
    return jsonify(order_service.get_order(order_id))

@api_bp.post("/orders")
def create_order():
    return jsonify(order_service.create_order(request.get_json(silent=True) or {}))

@api_bp.put("/orders/<order_id>")  # pyright: ignore[reportUndefinedVariable] # pyright: ignore[reportUndefinedVariable]
def update_order(order_id: str):
    return jsonify(order_service.update_order(order_id, request.get_json(silent=True) or {}))

@api_bp.delete("/orders/<order_id>")
def delete_order(order_id: str):
    return jsonify(order_service.delete_order(order_id))

@api_bp.get("/orders/search")
def search_orders():
    return jsonify(order_service.search_orders(request.args.get("query")))

@api_bp.get("/orders/user/<user_id>")
def get_orders_by_user_id(user_id: str):
    return jsonify(order_service.get_orders_by_user_id(user_id))

@api_bp.get("/orders/table/<table_id>")
def get_orders_by_table_id(table_id: str):
    return jsonify(order_service.get_orders_by_table_id(table_id))

@api_bp.get("/orders/status/<status>")
def get_orders_by_status(status: str):
    return jsonify(order_service.get_orders_by_status(status))

@api_bp.get("/orders/date/<date>")
def get_orders_by_date(date: str):
    return jsonify(order_service.get_orders_by_date(date))  
