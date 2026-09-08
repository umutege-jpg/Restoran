
from datetime import datetime, timezone

from bson import ObjectId
from werkzeug.security import check_password_hash, generate_password_hash


class User:
    def __init__(
        self,
        email: str,
        name: str,
        password_hash: str = "",
        role: str = "customer",
        is_active: bool = True,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        _id: ObjectId | None = None,
        google_id: str = "",
    ):
        self.id = str(_id) if _id else None
        self.email = email
        self.name = name
        self.password_hash = password_hash
        self.role = role
        self.is_active = is_active
        self.created_at = created_at or datetime.now(timezone.utc)
        self.updated_at = updated_at or datetime.now(timezone.utc)
        self.google_id = google_id

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_document(self) -> dict:
        return {
            "email": self.email,
            "name": self.name,
            "password_hash": self.password_hash,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "google_id": self.google_id,
        }

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "google_id": self.google_id,
        }

    @classmethod
    def from_document(cls, document: dict | None) -> "User | None":
        if not document:
            return None
        return cls(
            _id=document.get("_id"),
            email=document["email"],
            name=document["name"],
            password_hash=document.get("password_hash", ""),
            role=document.get("role", "customer"),
            is_active=document.get("is_active", True),
            created_at=document.get("created_at"),
            updated_at=document.get("updated_at"),
            google_id=document.get("google_id", ""),
        )




