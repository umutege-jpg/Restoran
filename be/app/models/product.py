from datetime import datetime, timezone

from bson import ObjectId


class Product:
    def __init__(
        self,
        name: str,
        category_id: str,
        price: float,
        description: str = "",
        image_url: str = "",
        sort_order: int = 0,
        is_active: bool = True,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        _id: ObjectId | None = None,
    ):
        self.id = str(_id) if _id else None
        self.name = name
        self.category_id = category_id
        self.price = price
        self.description = description
        self.image_url = image_url
        self.sort_order = sort_order
        self.is_active = is_active
        self.created_at = created_at or datetime.now(timezone.utc)
        self.updated_at = updated_at or datetime.now(timezone.utc)

    def to_document(self) -> dict:
        return {
            "name": self.name,
            "category_id": self.category_id,
            "price": self.price,
            "description": self.description,
            "image_url": self.image_url,
            "sort_order": self.sort_order,
            "is_active": self.is_active,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "category_id": self.category_id,
            "price": self.price,
            "description": self.description,
            "image_url": self.image_url,
            "sort_order": self.sort_order,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    def from_document(cls, document: dict | None) -> "Product | None":
        if not document:
            return None
        return cls(
            _id=document.get("_id"),
            name=document["name"],
            category_id=document["category_id"],
            price=document["price"],
            description=document.get("description", ""),
            image_url=document.get("image_url", ""),
            sort_order=document.get("sort_order", 0),
            is_active=document.get("is_active", True),
            created_at=document.get("created_at"),
            updated_at=document.get("updated_at"),
        )
