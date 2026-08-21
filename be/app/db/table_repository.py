from msilib import Table
from bson import ObjectId
from bson.errors import InvalidId
from Restoran.be.app.db import get_db


class TableNotFoundError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)
        self.status_code = 404


class TableRepository:
    @property
    def collection(self):
        return get_db().tables

    def get_by_id(self, table_id: str) -> Table:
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
        documents = self.collection.find()
        return [Table.from_document(document) for document in documents]
    
    def add(self, table: Table) -> Table:
        result = self.collection.insert_one(table.to_document())
        table.id = str(result.inserted_id)
        return table

    def update(self, table: Table) -> Table:
        result = self.collection.update_one({"_id": ObjectId(table.id)}, {"$set": table.to_document()})
        if result.modified_count == 0:
            raise TableNotFoundError(f"Table with id {table.id} not found")
        return table

    def delete(self, table: Table) -> bool:
        result = self.collection.delete_one({"_id": ObjectId(table.id)})
        return result.deleted_count > 0
    def search(self, query: str) -> list[Table]:
        documents = self.collection.find({"$text": {"$search": query}})
        return [Table.from_document(document) for document in documents]

    def get_all(self) -> list[Table]:
        documents = self.collection.find()
        return [Table.from_document(document) for document in documents]
    
    def get_available_tables(self) -> list[Table]:
        documents = self.collection.find({"status": "available"})
        return [Table.from_document(document) for document in documents]

    def get_unavailable_tables(self) -> list[Table]:
        documents = self.collection.find({"status": "unavailable"})
        return [Table.from_document(document) for document in documents]

    def get_tables_by_capacity(self, capacity: int) -> list[Table]:
        documents = self.collection.find({"capacity": capacity})
        return [Table.from_document(document) for document in documents]

    def get_tables_by_status(self, status: str) -> list[Table]:
        documents = self.collection.find({"status": status})
        return [Table.from_document(document) for document in documents]
    
    def get_tables_by_number(self, number: int) -> list[Table]:
        documents = self.collection.find({"number": number})
        return [Table.from_document(document) for document in documents]

    def get_tables_by_capacity_and_status(self, capacity: int, status: str) -> list[Table]:
        documents = self.collection.find({"capacity": capacity, "status": status})
        return [Table.from_document(document) for document in documents]

    def get_tables_by_number_and_status(self, number: int, status: str) -> list[Table]:
        documents = self.collection.find({"number": number, "status": status})
        return [Table.from_document(document) for document in documents]

    def get_tables_by_capacity_and_number(self, capacity: int, number: int) -> list[Table]:
        documents = self.collection.find({"capacity": capacity, "number": number})
        return [Table.from_document(document) for document in documents]

    def get_tables_by_capacity_and_number_and_status(self, capacity: int, number: int, status: str) -> list[Table]:
        documents = self.collection.find({"capacity": capacity, "number": number, "status": status})
        return [Table.from_document(document) for document in documents]

    def get_tables_by_number_and_capacity_and_status(self, number: int, capacity: int, status: str) -> list[Table]:
        documents = self.collection.find({"number": number, "capacity": capacity, "status": status})
        return [Table.from_document(document) for document in documents]
        
    def get_tables_by_capacity_and_number_and_status(self, capacity: int, number: int, status: str) -> list[Table]:
        documents = self.collection.find({"capacity": capacity, "number": number, "status": status})
        return [Table.from_document(document) for document in documents]

    def get_tables_by_number_and_capacity_and_status(self, number: int, capacity: int, status: str) -> list[Table]:
        documents = self.collection.find({"number": number, "capacity": capacity, "status": status})
        return [Table.from_document(document) for document in documents]

    def get_tables_by_capacity_and_number_and_status(self, capacity: int, number: int, status: str) -> list[Table]:
        documents = self.collection.find({"capacity": capacity, "number": number, "status": status})
        return [Table.from_document(document) for document in documents]