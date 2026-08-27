from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from app.db import get_db
from app.models.table import Table


class TableRepository:
    @property
    def collection(self):
        return get_db().tables

    def get_by_id(self, table_id: str) -> Table | None:
        try:
            object_id = ObjectId(table_id)
        except (InvalidId, TypeError):
            return None
        document = self.collection.find_one({"_id": object_id})
        return Table.from_document(document)

    def get_by_number(self, number: int) -> Table | None:
        document = self.collection.find_one({"number": number})
        return Table.from_document(document)

    def get_all(self) -> list[Table]:
        documents = self.collection.find().sort("number", 1)
        return [Table.from_document(document) for document in documents]

    def add(self, table: Table) -> Table:
        result = self.collection.insert_one(table.to_document())
        table.id = str(result.inserted_id)
        return table

    def update(self, table: Table) -> Table:
        table.updated_at = datetime.now(timezone.utc)
        self.collection.update_one(
            {"_id": ObjectId(table.id)},
            {"$set": table.to_document()},
        )
        return table

    def delete(self, table: Table) -> None:
        self.collection.delete_one({"_id": ObjectId(table.id)})

    def search(self, query: str) -> list[Table]:
        filters: list[dict] = [{"status": {"$regex": query, "$options": "i"}}]
        if query.isdigit():
            number = int(query)
            filters.append({"number": number})
            filters.append({"capacity": number})
        documents = self.collection.find({"$or": filters}).sort("number", 1)
        return [Table.from_document(document) for document in documents]

    def get_available_tables(self) -> list[Table]:
        documents = self.collection.find({"status": "available"}).sort("number", 1)
        return [Table.from_document(document) for document in documents]

    def get_unavailable_tables(self) -> list[Table]:
        documents = self.collection.find({"status": {"$ne": "available"}}).sort(
            "number", 1
        )
        return [Table.from_document(document) for document in documents]

    def get_tables_by_capacity(self, capacity: int) -> list[Table]:
        documents = self.collection.find({"capacity": capacity}).sort("number", 1)
        return [Table.from_document(document) for document in documents]

    def get_tables_by_status(self, status: str) -> list[Table]:
        documents = self.collection.find({"status": status}).sort("number", 1)
        return [Table.from_document(document) for document in documents]

    def get_tables_by_number(self, number: int) -> list[Table]:
        documents = self.collection.find({"number": number})
        return [Table.from_document(document) for document in documents]
