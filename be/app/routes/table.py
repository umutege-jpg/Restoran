from app.routes import api_bp
from app.services.table_service import TableService
from flask import jsonify, request


table_service = TableService()

@api_bp.get("/tables")
def list_tables():
    return jsonify(table_service.list_tables())  # pyright: ignore[reportUndefinedVariable]

@api_bp.get("/tables/<table_id>")
def get_table(table_id: str):
    return jsonify(table_service.get_table(table_id))  # pyright: ignore[reportUndefinedVariable]

@api_bp.post("/tables")
def create_table():
    return jsonify(table_service.create_table(request.get_json(silent=True) or {}))  # pyright: ignore[reportUndefinedVariable]

@api_bp.put("/tables/<table_id>")
def update_table(table_id: str):
    return jsonify(table_service.update_table(table_id, request.get_json(silent=True) or {}))  # pyright: ignore[reportUndefinedVariable]

@api_bp.delete("/tables/<table_id>")
def delete_table(table_id: str):
    return jsonify(table_service.delete_table(table_id))  # pyright: ignore[reportUndefinedVariable]

@api_bp.get("/tables/search")
def search_tables():
    return jsonify(table_service.search_tables(request.args.get("query")))  # pyright: ignore[reportUndefinedVariable]

@api_bp.get("/tables/available")
def get_available_tables():
    return jsonify(table_service.get_available_tables())  # pyright: ignore[reportUndefinedVariable]

@api_bp.get("/tables/unavailable")
def get_unavailable_tables():
    return jsonify(table_service.get_unavailable_tables())  # pyright: ignore[reportUndefinedVariable]

@api_bp.get("/tables/capacity/<capacity>")
def get_tables_by_capacity(capacity: int):
    return jsonify(table_service.get_tables_by_capacity(capacity))  # pyright: ignore[reportUndefinedVariable]

@api_bp.get("/tables/status/<status>")  
def get_tables_by_status(status: str):
    return jsonify(table_service.get_tables_by_status(status))  # pyright: ignore[reportUndefinedVariable]

@api_bp.get("/tables/number/<number>")
def get_tables_by_number(number: int):
    return jsonify(table_service.get_tables_by_number(number))  # pyright: ignore[reportUndefinedVariable]