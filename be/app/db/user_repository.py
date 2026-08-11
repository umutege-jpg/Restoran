from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from app.db import get_db
from app.models.user import User


class UserRepository:
    @property
    def collection(self):
        return get_db().users

    def get_by_id(self, user_id: str) -> User | None:
        try:
            object_id = ObjectId(user_id)
        except (InvalidId, TypeError):
            return None
        document = self.collection.find_one({"_id": object_id})
        return User.from_document(document)

    def get_by_email(self, email: str) -> User | None:
        document = self.collection.find_one({"email": email})
        return User.from_document(document)

    def get_all(self) -> list[User]:
        documents = self.collection.find().sort("created_at", 1)
        return [User.from_document(document) for document in documents]

    def add(self, user: User) -> User:
        result = self.collection.insert_one(user.to_document())
        user.id = str(result.inserted_id)
        return user

    def update(self, user: User) -> User:
        user.updated_at = datetime.now(timezone.utc)
        self.collection.update_one(
            {"_id": ObjectId(user.id)},
            {"$set": user.to_document()},
        )
        return user

    def delete(self, user: User) -> None:
        self.collection.delete_one({"_id": ObjectId(user.id)})
