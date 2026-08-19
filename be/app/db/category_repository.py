from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from app.db import get_db
from app.models.category import Category


class CategoryRepository:
    @property
    def collection(self):
        return get_db().categories

    def get_by_id(self, category_id: str) -> Category | None:
        try:
            object_id = ObjectId(category_id)
        except (InvalidId, TypeError):
            return None
        document = self.collection.find_one({"_id": object_id})
        return Category.from_document(document)

    def get_by_name(self, name: str) -> Category | None:
        document = self.collection.find_one({"name": name})
        return Category.from_document(document)

    def get_all(self) -> list[Category]:
        documents = self.collection.find().sort("sort_order", 1)
        return [Category.from_document(document) for document in documents]

    def add(self, category: Category) -> Category:
        result = self.collection.insert_one(category.to_document())
        category.id = str(result.inserted_id)
        return category

    def update(self, category: Category) -> Category:
        category.updated_at = datetime.now(timezone.utc)
        self.collection.update_one(
            {"_id": ObjectId(category.id)},
            {"$set": category.to_document()},
        )
        return category

    def delete(self, category: Category) -> None:
        self.collection.delete_one({"_id": ObjectId(category.id)})

    def search(self, query: str) -> list[Category]:
        documents = self.collection.find(
            {
                "$or": [
                    {"name": {"$regex": query, "$options": "i"}},
                    {"description": {"$regex": query, "$options": "i"}},
                ]
            }
        ).sort("sort_order", 1)
        return [Category.from_document(document) for document in documents]
