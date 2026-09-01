from app.db.order_repository import OrderRepository
from app.db.user_repository import UserRepository
from app.models.user import User


class UserServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class UserService:
    def __init__(
        self,
        repository: UserRepository | None = None,
        order_repository: OrderRepository | None = None,
    ):
        self.repository = repository or UserRepository()
        self.order_repository = order_repository or OrderRepository()

    def list_users(self) -> list[dict]:
        users = self.repository.get_all()
        return [user.to_dict() for user in users]

    def get_user(self, user_id: str) -> dict:
        user = self.repository.get_by_id(user_id)
        if not user:
            raise UserServiceError("User not found", 404)
        return user.to_dict()

    def create_user(self, data: dict) -> dict:
        email = (data.get("email") or "").strip().lower()
        name = (data.get("name") or "").strip()
        password = data.get("password") or ""
        role = (data.get("role") or "customer").strip()

        if not email or not name or not password:
            raise UserServiceError("email, name and password are required")

        if self.repository.get_by_email(email):
            raise UserServiceError("Email already exists", 409)

        user = User(email=email, name=name, role=role)
        user.set_password(password)
        created = self.repository.add(user)
        return created.to_dict()

    def update_user(self, user_id: str, data: dict) -> dict:
        user = self.repository.get_by_id(user_id)
        if not user:
            raise UserServiceError("User not found", 404)

        if "email" in data:
            email = (data.get("email") or "").strip().lower()
            if not email:
                raise UserServiceError("email cannot be empty")
            existing = self.repository.get_by_email(email)
            if existing and existing.id != user.id:
                raise UserServiceError("Email already exists", 409)
            user.email = email

        if "name" in data:
            name = (data.get("name") or "").strip()
            if not name:
                raise UserServiceError("name cannot be empty")
            user.name = name

        if "role" in data:
            role = (data.get("role") or "").strip()
            if not role:
                raise UserServiceError("role cannot be empty")
            user.role = role

        if "is_active" in data:
            user.is_active = bool(data["is_active"])

        if "password" in data:
            password = data.get("password") or ""
            if not password:
                raise UserServiceError("password cannot be empty")
            user.set_password(password)

        updated = self.repository.update(user)
        return updated.to_dict()

    def delete_user(self, user_id: str) -> None:
        user = self.repository.get_by_id(user_id)
        if not user:
            raise UserServiceError("User not found", 404)
        if self.order_repository.get_by_user_id(user_id):
            raise UserServiceError("User has orders", 409)
        self.repository.delete(user)

    def login(self, data: dict) -> dict:
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""
        if not email or not password:
            raise UserServiceError("email and password are required")
        user = self.repository.get_by_email(email)
        if not user or not user.check_password(password):
            raise UserServiceError("Invalid credentials", 401)
        if not user.is_active:
            raise UserServiceError("User is not active", 403)
        from app.auth import create_access_token
        return {
            "access_token": create_access_token(user),
            "user": user.to_dict(),
        }