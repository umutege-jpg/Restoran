import datetime
from bson import ObjectId
from bson.errors import InvalidId
from Restoran.be.app.db import get_db
from Restoran.be.app.models import Order


class OrderNotFoundError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)
        self.status_code = 404
        


class OrderRepository:

    @property
    def collection(self):
        return get_db().orders

    def get_by_id(self, order_id: str) -> Order:
        try:
            object_id = ObjectId(order_id)
        except (InvalidId, TypeError):
            return None
        document = self.collection.find_one({"_id": object_id})
        return Order.from_document(document)

    def get_by_user_id(self, user_id: str) -> list[Order]:
        documents = self.collection.find({"user_id": user_id})
        return [Order.from_document(document) for document in documents]

    def get_by_table_id(self, table_id: str) -> list[Order]:
        documents = self.collection.find({"table_id": table_id})
        return [Order.from_document(document) for document in documents]

    def add(self, order: Order) -> Order:
        result = self.collection.insert_one(order.to_document())
        order.id = str(result.inserted_id)
        return order

    def update(self, order: Order) -> Order:
        result = self.collection.update_one({"_id": ObjectId(order.id)}, {"$set": order.to_document()})
        if result.modified_count == 0:
            raise OrderNotFoundError(f"Order with id {order.id} not found")
        return order

    def delete(self, order: Order) -> bool:
        result = self.collection.delete_one({"_id": ObjectId(order.id)})
        return result.deleted_count > 0

    def search(self, query: str) -> list[Order]:
        documents = self.collection.find({"$text": {"$search": query}})
        return [Order.from_document(document) for document in documents]

    def get_all(self) -> list[Order]:
        documents = self.collection.find()
        return [Order.from_document(document) for document in documents]
    

    def get_by_status(self, status: str) -> list[Order]:
        documents = self.collection.find({"status": status})
        return [Order.from_document(document) for document in documents]

    def get_by_date(self, date: datetime.date) -> list[Order]:
        documents = self.collection.find({"created_at": {"$gte": date, "$lte": date + datetime.timedelta(days=1)}})
        return [Order.from_document(document) for document in documents]