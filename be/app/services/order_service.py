import datetime
from Restoran.be.app.db.order_repository import OrderRepository
from Restoran.be.app.models import Order

class OrderServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class OrderService:
    def __init__(self, repository: OrderRepository | None = None):
        self.repository = repository or OrderRepository()

    def list_orders(self) -> list[Order]:
        return self.repository.get_all()

    def get_order(self, order_id: str) -> Order:
        order = self.repository.get_by_id(order_id)
        if not order:
            raise OrderServiceError("Order not found", 404)
        return order

    def create_order(self, data: dict) -> Order:
        user_id = data.get("user_id")
        table_id = data.get("table_id")
        items = data.get("items", [])
        status = data.get("status", "pending")
        note = data.get("note", "")
        is_active = data.get("is_active", True)
        created_at = data.get("created_at", datetime.now())
        updated_at = data.get("updated_at", datetime.now())
        order = Order(user_id=user_id, table_id=table_id, items=items, status=status, note=note, is_active=is_active, created_at=created_at, updated_at=updated_at)
        return self.repository.add(order)

    def update_order(self, order_id: str, data: dict) -> Order:
        order = self.repository.get_by_id(order_id)
        if not order:
            raise OrderServiceError("Order not found", 404)

        #order.update(**data) => Aşağıdaki kod ile aynı şeydir
        order.user_id = data.get("user_id", order.user_id)
        order.table_id = data.get("table_id", order.table_id)
        order.items = data.get("items", order.items)
        order.status = data.get("status", order.status)
        order.note = data.get("note", order.note)
        order.is_active = data.get("is_active", order.is_active)
        order.created_at = data.get("created_at", order.created_at)
        order.updated_at = data.get("updated_at", order.updated_at)

        return self.repository.update(order)
        

    def delete_order(self, order_id: str) -> bool:
        order = self.repository.get_by_id(order_id)
        if not order:
            raise OrderServiceError("Order not found", 404)
        return self.repository.delete(order)

    def search_orders(self, query: str) -> list[Order]:
        return self.repository.search(query)

    def get_orders_by_user_id(self, user_id: str) -> list[Order]:
        return self.repository.get_by_user_id(user_id)

    def get_orders_by_table_id(self, table_id: str) -> list[Order]:
        return self.repository.get_by_table_id(table_id)

    def get_orders_by_status(self, status: str) -> list[Order]:
        return self.repository.get_by_status(status)

    def get_orders_by_date(self, date: datetime.date) -> list[Order]:
        return self.repository.get_by_date(date)