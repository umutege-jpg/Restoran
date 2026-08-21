from app.db.table_repository import TableRepository
from app.models.table import Table


class TableServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code

class TableService:
    def __init__(self, repository: TableRepository | None = None):
        self.repository = repository or TableRepository()

    def list_tables(self) -> list[Table]:
        return self.repository.get_all()

    def get_table(self, table_id: str) -> Table:
        table = self.repository.get_by_id(table_id)
        if not table:
            raise TableServiceError("Table not found", 404)
        return table

    def create_table(self, data: dict) -> Table:
        number = data.get("number")
        capacity = data.get("capacity")
        status = data.get("status", "available")

        
        table = Table(number=number, capacity=capacity, status=status)
        return self.repository.add(table)

    def get_table_by_number(self, number: int) -> Table:
        table = self.repository.get_by_number(number)
        if not table:
            raise TableServiceError("Table not found", 404)
        return table

    def get_table_by_capacity(self, capacity: int) -> Table:
        table = self.repository.get_by_capacity(capacity)
        if not table:
            raise TableServiceError("Table not found", 404)
        return table

    def update_table(self, table_id: str, data: dict) -> Table:
        table = self.repository.get_by_id(table_id)
        if not table:
            raise TableServiceError("Table not found", 404)
        table.number = data.get("number", table.number)
        table.capacity = data.get("capacity", table.capacity)
        table.status = data.get("status", table.status)
        return self.repository.update(table)

    def delete_table(self, table_id: str) -> bool:
        table = self.repository.get_by_id(table_id)
        if not table:
            raise TableServiceError("Table not found", 404)
        return self.repository.delete(table)

    def search_tables(self, query: str) -> list[Table]:
        return self.repository.search(query)

    def get_available_tables(self) -> list[Table]:
        return self.repository.get_available_tables()

    def get_unavailable_tables(self) -> list[Table]:
        return self.repository.get_unavailable_tables()

    def get_tables_by_capacity(self, capacity: int) -> list[Table]:
        return self.repository.get_tables_by_capacity(capacity)

    def get_tables_by_status(self, status: str) -> list[Table]:
        return self.repository.get_tables_by_status(status)

    def get_tables_by_number(self, number: int) -> list[Table]:
        return self.repository.get_tables_by_number(number)
