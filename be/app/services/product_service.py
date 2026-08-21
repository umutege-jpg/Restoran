from app.db.category_repository import CategoryRepository
from app.db.product_repository import ProductRepository
from app.models.product import Product


class ProductServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ProductService:
    def __init__(
        self,
        repository: ProductRepository | None = None,
        category_repository: CategoryRepository | None = None,
    ):
        self.repository = repository or ProductRepository()
        self.category_repository = category_repository or CategoryRepository()

    def list_products(self) -> list[dict]:
        products = self.repository.get_all()
        return [product.to_dict() for product in products]

    def list_products_by_category(self, category_id: str) -> list[dict]:
        category = self.category_repository.get_by_id(category_id)
        if not category:
            raise ProductServiceError("Category not found", 404)
        products = self.repository.get_by_category_id(category_id)
        return [product.to_dict() for product in products]

    def get_product(self, product_id: str) -> dict:
        product = self.repository.get_by_id(product_id)
        if not product:
            raise ProductServiceError("Product not found", 404)
        return product.to_dict()

    def create_product(self, data: dict) -> dict:
        name = (data.get("name") or "").strip()
        category_id = (data.get("category_id") or "").strip()
        description = (data.get("description") or "").strip()
        image_url = (data.get("image_url") or "").strip()
        sort_order = data.get("sort_order", 0)
        is_active = data.get("is_active", True)

        if not name or not category_id:
            raise ProductServiceError("name and category_id are required")

        if "price" not in data:
            raise ProductServiceError("price is required")

        price = self._parse_price(data.get("price"))
        self._ensure_category_exists(category_id)

        if self.repository.get_by_name(name):
            raise ProductServiceError("Product already exists", 409)

        product = Product(
            name=name,
            category_id=category_id,
            price=price,
            description=description,
            image_url=image_url,
            sort_order=sort_order,
            is_active=bool(is_active),
        )
        created = self.repository.add(product)
        return created.to_dict()

    def update_product(self, product_id: str, data: dict) -> dict:
        product = self.repository.get_by_id(product_id)
        if not product:
            raise ProductServiceError("Product not found", 404)

        if "name" in data:
            name = (data.get("name") or "").strip()
            if not name:
                raise ProductServiceError("name cannot be empty")
            existing = self.repository.get_by_name(name)
            if existing and existing.id != product.id:
                raise ProductServiceError("Product already exists", 409)
            product.name = name

        if "category_id" in data:
            category_id = (data.get("category_id") or "").strip()
            if not category_id:
                raise ProductServiceError("category_id cannot be empty")
            self._ensure_category_exists(category_id)
            product.category_id = category_id

        if "price" in data:
            product.price = self._parse_price(data.get("price"))

        if "description" in data:
            product.description = (data.get("description") or "").strip()

        if "image_url" in data:
            product.image_url = (data.get("image_url") or "").strip()

        if "sort_order" in data:
            product.sort_order = data.get("sort_order", 0)

        if "is_active" in data:
            product.is_active = bool(data["is_active"])

        updated = self.repository.update(product)
        return updated.to_dict()

    def delete_product(self, product_id: str) -> None:
        product = self.repository.get_by_id(product_id)
        if not product:
            raise ProductServiceError("Product not found", 404)
        self.repository.delete(product)

    def search_products(self, query: str) -> list[dict]:
        products = self.repository.search(query)
        return [product.to_dict() for product in products]

    def _ensure_category_exists(self, category_id: str) -> None:
        if not self.category_repository.get_by_id(category_id):
            raise ProductServiceError("Category not found", 404)

    @staticmethod
    def _parse_price(value) -> float:
        try:
            price = float(value)
        except (TypeError, ValueError):
            raise ProductServiceError("price must be a number")
        if price < 0:
            raise ProductServiceError("price cannot be negative")
        return price
