from datetime import datetime, timezone

from bson import ObjectId


class Table:
    def __init__(
        self,
        number: int,
        capacity: int = 4,
        status: str = "available",
        is_active: bool = True,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        _id: ObjectId | None = None,
    ):
        self.id = str(_id) if _id else None
        self.number = number
        self.capacity = capacity
        self.status = status
        self.is_active = is_active
        self.created_at = created_at or datetime.now(timezone.utc)
        self.updated_at = updated_at or datetime.now(timezone.utc)

    def to_document(self) -> dict:
        return {
            "number": self.number,
            "capacity": self.capacity,
            "status": self.status,
            "is_active": self.is_active,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "number": self.number,
            "capacity": self.capacity,
            "status": self.status,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    def from_document(cls, document: dict | None) -> "Table | None":
        if not document:
            return None
        return cls(
            _id=document.get("_id"),
            number=document["number"],
            capacity=document.get("capacity", 4),
            status=document.get("status", "available"),
            is_active=document.get("is_active", True),
            created_at=document.get("created_at"),
            updated_at=document.get("updated_at"),
        )
