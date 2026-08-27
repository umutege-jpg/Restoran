from datetime import datetime

from app.db.order_repository import OrderRepository
from app.db.product_repository import ProductRepository
from app.db.table_repository import TableRepository
from app.db.user_repository import UserRepository
from app.models.order import Order, OrderItem

ORDER_STATUSES = {
    "pending",
    "preparing",
    "ready",
    "served",
    "cancelled",
    "paid",
}


class OrderServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class OrderService:
    def __init__(
        self,
        repository: OrderRepository | None = None,
        user_repository: UserRepository | None = None,
        table_repository: TableRepository | None = None,
        product_repository: ProductRepository | None = None,
    ):
        self.repository = repository or OrderRepository()
        self.user_repository = user_repository or UserRepository()
        self.table_repository = table_repository or TableRepository()
        self.product_repository = product_repository or ProductRepository()

    def list_orders(self) -> list[dict]:
        return [order.to_dict() for order in self.repository.get_all()]

    def get_order(self, order_id: str) -> dict:
        order = self.repository.get_by_id(order_id)
        if not order:
            raise OrderServiceError("Order not found", 404)
        return order.to_dict()

    def create_order(self, data: dict) -> dict:
        user_id = (data.get("user_id") or "").strip()
        table_id = (data.get("table_id") or "").strip()
        status = (data.get("status") or "pending").strip()
        note = (data.get("note") or "").strip()
        is_active = data.get("is_active", True)

        if not user_id:
            raise OrderServiceError("user_id is required")
        if not data.get("items"):
            raise OrderServiceError("items are required")

        self._ensure_valid_status(status)
        self._ensure_user_exists(user_id)
        if table_id:
            self._ensure_table_exists(table_id)

        order = Order(
            user_id=user_id,
            table_id=table_id,
            items=self._parse_items(data.get("items")),
            status=status,
            note=note,
            is_active=bool(is_active),
        )
        created = self.repository.add(order)
        return created.to_dict()

    def update_order(self, order_id: str, data: dict) -> dict:
        order = self.repository.get_by_id(order_id)
        if not order:
            raise OrderServiceError("Order not found", 404)

        if "user_id" in data:
            user_id = (data.get("user_id") or "").strip()
            if not user_id:
                raise OrderServiceError("user_id cannot be empty")
            self._ensure_user_exists(user_id)
            order.user_id = user_id

        if "table_id" in data:
            table_id = (data.get("table_id") or "").strip()
            if table_id:
                self._ensure_table_exists(table_id)
            order.table_id = table_id

        if "items" in data:
            if not data.get("items"):
                raise OrderServiceError("items cannot be empty")
            order.items = self._parse_items(data.get("items"))

        if "status" in data:
            status = (data.get("status") or "").strip()
            if not status:
                raise OrderServiceError("status cannot be empty")
            self._ensure_valid_status(status)
            order.status = status

        if "note" in data:
            order.note = (data.get("note") or "").strip()

        if "is_active" in data:
            order.is_active = bool(data["is_active"])

        updated = self.repository.update(order)
        return updated.to_dict()

    def delete_order(self, order_id: str) -> None:
        order = self.repository.get_by_id(order_id)
        if not order:
            raise OrderServiceError("Order not found", 404)
        self.repository.delete(order)

    def search_orders(self, query: str) -> list[dict]:
        return [order.to_dict() for order in self.repository.search(query)]

    def get_orders_by_user_id(self, user_id: str) -> list[dict]:
        self._ensure_user_exists(user_id)
        return [order.to_dict() for order in self.repository.get_by_user_id(user_id)]

    def get_orders_by_table_id(self, table_id: str) -> list[dict]:
        self._ensure_table_exists(table_id)
        return [order.to_dict() for order in self.repository.get_by_table_id(table_id)]

    def get_orders_by_status(self, status: str) -> list[dict]:
        return [order.to_dict() for order in self.repository.get_by_status(status)]

    def get_orders_by_date(self, date_str: str) -> list[dict]:
        try:
            day = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            raise OrderServiceError("date must be YYYY-MM-DD")
        return [order.to_dict() for order in self.repository.get_by_date(day)]

    def _ensure_user_exists(self, user_id: str) -> None:
        if not self.user_repository.get_by_id(user_id):
            raise OrderServiceError("User not found", 404)

    def _ensure_table_exists(self, table_id: str) -> None:
        if not self.table_repository.get_by_id(table_id):
            raise OrderServiceError("Table not found", 404)

    def _parse_items(self, items: list | None) -> list[OrderItem]:
        if not isinstance(items, list):
            raise OrderServiceError("items must be a list")

        parsed_items: list[OrderItem] = []
        for raw_item in items:
            if not isinstance(raw_item, dict):
                raise OrderServiceError("each item must be an object")

            product_id = (raw_item.get("product_id") or "").strip()
            if not product_id:
                raise OrderServiceError("product_id is required for each item")

            quantity = self._parse_quantity(raw_item.get("quantity", 1))
            product = self.product_repository.get_by_id(product_id)
            if not product:
                raise OrderServiceError("Product not found", 404)

            parsed_items.append(
                OrderItem(
                    product_id=product.id,
                    name=product.name,
                    unit_price=product.price,
                    quantity=quantity,
                )
            )
        return parsed_items

    @staticmethod
    def _ensure_valid_status(status: str) -> None:
        if status not in ORDER_STATUSES:
            raise OrderServiceError(
                f"status must be one of: {', '.join(sorted(ORDER_STATUSES))}"
            )

    @staticmethod
    def _parse_quantity(value) -> int:
        try:
            quantity = int(value)
        except (TypeError, ValueError):
            raise OrderServiceError("quantity must be a number")
        if quantity < 1:
            raise OrderServiceError("quantity must be greater than 0")
        return quantity
