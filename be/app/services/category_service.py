from app.db.category_repository import CategoryRepository
from app.db.product_repository import ProductRepository
from app.models.category import Category


class CategoryServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class CategoryService:
    def __init__(
        self,
        repository: CategoryRepository | None = None,
        product_repository: ProductRepository | None = None,
    ):
        self.repository = repository or CategoryRepository()
        self.product_repository = product_repository or ProductRepository()

    def list_categories(self) -> list[dict]:
        categories = self.repository.get_all()
        return [category.to_dict() for category in categories]

    def get_category(self, category_id: str) -> dict:
        category = self.repository.get_by_id(category_id)
        if not category:
            raise CategoryServiceError("Category not found", 404)
        return category.to_dict()

    def create_category(self, data: dict) -> dict:
        name = (data.get("name") or "").strip()
        description = (data.get("description") or "").strip()
        sort_order = data.get("sort_order", 0)
        is_active = data.get("is_active", True)

        if not name:
            raise CategoryServiceError("name is required")

        if self.repository.get_by_name(name):
            raise CategoryServiceError("Category already exists", 409)

        category = Category(
            name=name,
            description=description,
            sort_order=sort_order,
            is_active=bool(is_active),
        )
        created = self.repository.add(category)
        return created.to_dict()

    def update_category(self, category_id: str, data: dict) -> dict:
        category = self.repository.get_by_id(category_id)
        if not category:
            raise CategoryServiceError("Category not found", 404)

        if "name" in data:
            name = (data.get("name") or "").strip()
            if not name:
                raise CategoryServiceError("name cannot be empty")
            existing = self.repository.get_by_name(name)
            if existing and existing.id != category.id:
                raise CategoryServiceError("Category already exists", 409)
            category.name = name

        if "description" in data:
            category.description = (data.get("description") or "").strip()

        if "sort_order" in data:
            category.sort_order = data.get("sort_order", 0)

        if "is_active" in data:
            category.is_active = bool(data["is_active"])

        updated = self.repository.update(category)
        return updated.to_dict()

    def delete_category(self, category_id: str) -> None:
        category = self.repository.get_by_id(category_id)
        if not category:
            raise CategoryServiceError("Category not found", 404)
        if self.product_repository.get_by_category_id(category_id):
            raise CategoryServiceError("Category has products", 409)
        self.repository.delete(category)

    def search_categories(self, query: str) -> list[dict]:
        categories = self.repository.search(query)
        return [category.to_dict() for category in categories]
