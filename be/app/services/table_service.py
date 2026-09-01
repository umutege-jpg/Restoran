
from app.models.table import Table
from app.db.order_repository import OrderRepository
from app.db.table_repository import TableRepository

TABLE_STATUSES = {"available", "occupied", "reserved", "unavailable"}


class TableServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class TableService:
    def __init__(
        self,
        repository: TableRepository | None = None,
        order_repository: OrderRepository | None = None,
    ):
        self.repository = repository or TableRepository()
        self.order_repository = order_repository or OrderRepository()

    def list_tables(self) -> list[dict]:
        return [table.to_dict() for table in self.repository.get_all()]

    def get_table(self, table_id: str) -> dict:
        table = self.repository.get_by_id(table_id)
        if not table:
            raise TableServiceError("Table not found", 404)
        return table.to_dict()

    def create_table(self, data: dict) -> dict:
        if "number" not in data:
            raise TableServiceError("number is required")

        number = self._parse_positive_int(data.get("number"), "number")
        capacity = self._parse_positive_int(data.get("capacity", 4), "capacity")
        status = (data.get("status") or "available").strip()
        is_active = data.get("is_active", True)

        self._ensure_valid_status(status)
        if self.repository.get_by_number(number):
            raise TableServiceError("Table number already exists", 409)

        table = Table(
            number=number,
            capacity=capacity,
            status=status,
            is_active=bool(is_active),
        )
        created = self.repository.add(table)
        return created.to_dict()

    def get_table_by_number(self, number: int) -> dict:
        table = self.repository.get_by_number(number)
        if not table:
            raise TableServiceError("Table not found", 404)
        return table.to_dict()

    def update_table(self, table_id: str, data: dict) -> dict:
        table = self.repository.get_by_id(table_id)
        if not table:
            raise TableServiceError("Table not found", 404)

        if "number" in data:
            number = self._parse_positive_int(data.get("number"), "number")
            existing = self.repository.get_by_number(number)
            if existing and existing.id != table.id:
                raise TableServiceError("Table number already exists", 409)
            table.number = number

        if "capacity" in data:
            table.capacity = self._parse_positive_int(data.get("capacity"), "capacity")

        if "status" in data:
            status = (data.get("status") or "").strip()
            if not status:
                raise TableServiceError("status cannot be empty")
            self._ensure_valid_status(status)
            table.status = status

        if "is_active" in data:
            table.is_active = bool(data["is_active"])

        updated = self.repository.update(table)
        return updated.to_dict()

    def delete_table(self, table_id: str) -> None:
        table = self.repository.get_by_id(table_id)
        if not table:
            raise TableServiceError("Table not found", 404)
        if self.order_repository.get_by_table_id(table_id):
            raise TableServiceError("Table has orders", 409)
        self.repository.delete(table)

    def search_tables(self, query: str) -> list[dict]:
        return [table.to_dict() for table in self.repository.search(query)]

    def get_available_tables(self) -> list[dict]:
        return [table.to_dict() for table in self.repository.get_available_tables()]

    def get_unavailable_tables(self) -> list[dict]:
        return [table.to_dict() for table in self.repository.get_unavailable_tables()]

    def get_tables_by_capacity(self, capacity: int) -> list[dict]:
        return [
            table.to_dict()
            for table in self.repository.get_tables_by_capacity(capacity)
        ]

    def get_tables_by_status(self, status: str) -> list[dict]:
        return [
            table.to_dict() for table in self.repository.get_tables_by_status(status)
        ]

    def get_tables_by_number(self, number: int) -> list[dict]:
        return [
            table.to_dict() for table in self.repository.get_tables_by_number(number)
        ]

    @staticmethod
    def _ensure_valid_status(status: str) -> None:
        if status not in TABLE_STATUSES:
            raise TableServiceError(
                f"status must be one of: {', '.join(sorted(TABLE_STATUSES))}"
            )

    @staticmethod
    def _parse_positive_int(value, field_name: str) -> int:
        try:
            parsed = int(value)
        except (TypeError, ValueError):
            raise TableServiceError(f"{field_name} must be a number")
        if parsed < 1:
            raise TableServiceError(f"{field_name} must be greater than 0")
        return parsed
