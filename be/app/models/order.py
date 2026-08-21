from datetime import datetime, timezone

from bson import ObjectId


class OrderItem:
    def __init__(
        self,
        product_id: str,
        name: str,
        unit_price: float,
        quantity: int = 1,
    ):
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity

    @property
    def subtotal(self) -> float:
        return self.unit_price * self.quantity

    def to_document(self) -> dict:
        return {
            "product_id": self.product_id,
            "name": self.name,
            "unit_price": self.unit_price,
            "quantity": self.quantity,
            "subtotal": self.subtotal,
        }

    def to_dict(self) -> dict:
        return self.to_document()

    @classmethod
    def from_document(cls, document: dict | None) -> "OrderItem | None":
        if not document:
            return None
        return cls(
            product_id=document["product_id"],
            name=document["name"],
            unit_price=document["unit_price"],
            quantity=document.get("quantity", 1),
        )


class Order:
    def __init__(
        self,
        user_id: str,
        table_id: str = "",
        items: list[OrderItem] | None = None,
        status: str = "pending",
        note: str = "",
        is_active: bool = True,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        _id: ObjectId | None = None,
    ):
        self.id = str(_id) if _id else None
        self.user_id = user_id
        self.table_id = table_id
        self.items = items or []
        self.status = status
        self.note = note
        self.is_active = is_active
        self.created_at = created_at or datetime.now(timezone.utc)
        self.updated_at = updated_at or datetime.now(timezone.utc)

    @property
    def total(self) -> float:
        return sum(item.subtotal for item in self.items)

    def to_document(self) -> dict:
        return {
            "user_id": self.user_id,
            "table_id": self.table_id,
            "items": [item.to_document() for item in self.items],
            "status": self.status,
            "note": self.note,
            "total": self.total,
            "is_active": self.is_active,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "table_id": self.table_id,
            "items": [item.to_dict() for item in self.items],
            "status": self.status,
            "note": self.note,
            "total": self.total,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    def from_document(cls, document: dict | None) -> "Order | None":
        if not document:
            return None
        return cls(
            _id=document.get("_id"),
            user_id=document["user_id"],
            table_id=document.get("table_id", ""),
            items=[
                item
                for item in (
                    OrderItem.from_document(raw_item)
                    for raw_item in document.get("items", [])
                )
                if item is not None
            ],
            status=document.get("status", "pending"),
            note=document.get("note", ""),
            is_active=document.get("is_active", True),
            created_at=document.get("created_at"),
            updated_at=document.get("updated_at"),
        )
