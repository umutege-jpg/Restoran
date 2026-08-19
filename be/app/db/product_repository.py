from bson import ObjectId
from bson.errors import InvalidId
from be.app.db import get_db
from be.app.models import Product


class ProductRepositoryError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class ProductRepository:

    @property
    def collection(self):
        return get_db().products

    def get_by_id(self, product_id: str) -> Product | None:
        try:
            object_id = ObjectId(product_id)
        except (InvalidId, TypeError):
            raise ProductRepositoryError("Invalid product ID", 400)
        document = self.collection.find_one({"_id": object_id})
        return Product.from_document(document)

    def get_by_name(self, name: str) -> Product | None:
        document = self.collection.find_one({"name": name})
        return Product.from_document(document)

    def get_all(self) -> list[Product]:
        documents = self.collection.find().sort("sort_order", 1)
        return [Product.from_document(document) for document in documents]

    def add(self, product: Product) -> Product:
        result = self.collection.insert_one(product.to_document())
        product.id = str(result.inserted_id)
        return product

    def add_many(self, products: list[Product]) -> list[Product]:
        documents = [product.to_document() for product in products]
        result = self.collection.insert_many(documents)
        return [Product.from_document(document) for document in result.inserted_ids]

    def update(self, product: Product) -> Product:
        result = self.collection.update_one({"_id": ObjectId(product.id)}, {"$set": product.to_document()})
        if result.modified_count == 0:
            raise ProductRepositoryError("Product not found")
        return product

    def delete(self, product: Product) -> None:
        result = self.collection.delete_one({"_id": ObjectId(product.id)})
        if result.deleted_count == 0:
            raise ProductRepositoryError("Product not found")

    def search(self, query: str) -> list[Product]:
        documents = self.collection.find({"$text": {"$search": query}}).sort("sort_order", 1)
        return [Product.from_document(document) for document in documents]

    def get_by_category_id(self, category_id: str) -> list[Product]:
        documents = self.collection.find({"category_id": category_id}).sort("sort_order", 1)