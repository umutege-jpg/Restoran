from datetime import date, datetime, timedelta, timezone

from bson import ObjectId
from bson.errors import InvalidId

from app.db import get_db
from app.models.order import Order


class OrderRepository:
    @property
    def collection(self):
        return get_db().orders

    def get_by_id(self, order_id: str) -> Order | None:
        try:
            object_id = ObjectId(order_id)
        except (InvalidId, TypeError):
            return None
        document = self.collection.find_one({"_id": object_id})
        return Order.from_document(document)

    def get_by_user_id(self, user_id: str) -> list[Order]:
        documents = self.collection.find({"user_id": user_id}).sort("created_at", -1)
        return [Order.from_document(document) for document in documents]

    def get_by_table_id(self, table_id: str) -> list[Order]:
        documents = self.collection.find({"table_id": table_id}).sort("created_at", -1)
        return [Order.from_document(document) for document in documents]

    def add(self, order: Order) -> Order:
        result = self.collection.insert_one(order.to_document())
        order.id = str(result.inserted_id)
        return order

    def update(self, order: Order) -> Order:
        order.updated_at = datetime.now(timezone.utc)
        self.collection.update_one(
            {"_id": ObjectId(order.id)},
            {"$set": order.to_document()},
        )
        return order

    def delete(self, order: Order) -> None:
        self.collection.delete_one({"_id": ObjectId(order.id)})

    def search(self, query: str) -> list[Order]:
        documents = self.collection.find(
            {
                "$or": [
                    {"note": {"$regex": query, "$options": "i"}},
                    {"status": {"$regex": query, "$options": "i"}},
                    {"items.name": {"$regex": query, "$options": "i"}},
                ]
            }
        ).sort("created_at", -1)
        return [Order.from_document(document) for document in documents]

    def get_all(self) -> list[Order]:
        documents = self.collection.find().sort("created_at", -1)
        return [Order.from_document(document) for document in documents]

    def get_by_status(self, status: str) -> list[Order]:
        documents = self.collection.find({"status": status}).sort("created_at", -1)
        return [Order.from_document(document) for document in documents]

    def get_by_date(self, day: date) -> list[Order]:
        start = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
        end = start + timedelta(days=1)
        documents = self.collection.find(
            {"created_at": {"$gte": start, "$lt": end}}
        ).sort("created_at", -1)
        return [Order.from_document(document) for document in documents]
