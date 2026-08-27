from flask import jsonify, request

from app.routes import api_bp
from app.services.table_service import TableService, TableServiceError

table_service = TableService()


@api_bp.get("/tables")
def list_tables():
    return jsonify(table_service.list_tables())


@api_bp.get("/tables/search")
def search_tables():
    query = (request.args.get("query") or "").strip()
    if not query:
        return jsonify({"error": "Query is required"}), 400
    return jsonify(table_service.search_tables(query))


@api_bp.get("/tables/available")
def get_available_tables():
    return jsonify(table_service.get_available_tables())


@api_bp.get("/tables/unavailable")
def get_unavailable_tables():
    return jsonify(table_service.get_unavailable_tables())


@api_bp.get("/tables/capacity/<int:capacity>")
def get_tables_by_capacity(capacity: int):
    return jsonify(table_service.get_tables_by_capacity(capacity))


@api_bp.get("/tables/status/<status>")
def get_tables_by_status(status: str):
    return jsonify(table_service.get_tables_by_status(status))


@api_bp.get("/tables/number/<int:number>")
def get_tables_by_number(number: int):
    return jsonify(table_service.get_tables_by_number(number))


@api_bp.get("/tables/<table_id>")
def get_table(table_id: str):
    try:
        return jsonify(table_service.get_table(table_id))
    except TableServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.post("/tables")
def create_table():
    try:
        table = table_service.create_table(request.get_json(silent=True) or {})
        return jsonify(table), 201
    except TableServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.put("/tables/<table_id>")
def update_table(table_id: str):
    try:
        table = table_service.update_table(
            table_id, request.get_json(silent=True) or {}
        )
        return jsonify(table)
    except TableServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@api_bp.delete("/tables/<table_id>")
def delete_table(table_id: str):
    try:
        table_service.delete_table(table_id)
        return "", 204
    except TableServiceError as exc:
        return jsonify({"error": exc.message}), exc.status_code
