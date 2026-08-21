from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from app.db import get_db
from app.models.product import Product


class ProductRepository:
    @property
    def collection(self):
        return get_db().products

    def get_by_id(self, product_id: str) -> Product | None:
        try:
            object_id = ObjectId(product_id)
        except (InvalidId, TypeError):
            return None
        document = self.collection.find_one({"_id": object_id})
        return Product.from_document(document)

    def get_by_name(self, name: str) -> Product | None:
        document = self.collection.find_one({"name": name})
        return Product.from_document(document)

    def get_by_category_id(self, category_id: str) -> list[Product]:
        documents = self.collection.find({"category_id": category_id}).sort("sort_order", 1)
        return [Product.from_document(document) for document in documents]

    def get_all(self) -> list[Product]:
        documents = self.collection.find().sort("sort_order", 1)
        return [Product.from_document(document) for document in documents]

    def add(self, product: Product) -> Product:
        result = self.collection.insert_one(product.to_document())
        product.id = str(result.inserted_id)
        return product

    def update(self, product: Product) -> Product:
        product.updated_at = datetime.now(timezone.utc)
        self.collection.update_one(
            {"_id": ObjectId(product.id)},
            {"$set": product.to_document()},
        )
        return product

    def delete(self, product: Product) -> None:
        self.collection.delete_one({"_id": ObjectId(product.id)})

    def search(self, query: str) -> list[Product]:
        documents = self.collection.find(
            {
                "$or": [
                    {"name": {"$regex": query, "$options": "i"}},
                    {"description": {"$regex": query, "$options": "i"}},
                ]
            }
        ).sort("sort_order", 1)
        return [Product.from_document(document) for document in documents]
