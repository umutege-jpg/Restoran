from flask import request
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

    def login_with_google(self, data: dict) -> dict:
        id_token_str = (data.get("id_token") or "").strip()
        if not id_token_str:
            raise UserServiceError("id_token is required", 400)

        from flask import current_app
        from google.auth.transport import requests as google_requests
        from google.oauth2 import id_token

        client_id = current_app.config.get("GOOGLE_CLIENT_ID") or ""
        if not client_id:
            raise UserServiceError("Google client ID is not configured", 500)

        try:
            payload = id_token.verify_auth2._token(
                id_token_str,
                google_requests.Request(),
                client_id
            )
        except Exception:
            raise UserServiceError("Invalid Google Token",401)

        if payload.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
            raise UserServiceError("Invalid Issuer",401)
        if not payload.get("email_verified"):
            raise UserServiceError("Google email is not verified", 401)

        google_id = payload.get("sub", "")
        email = (payload.get("email") or "").strip().lower()
        name = (payload.get("name") or "").strip()
        if not google_id or not email:
            raise UserServiceError("Google email is not provided", 401)

        user = self.repository.get_by_email(email)
        if not user:
            user= User(
                email=email,
                name=name,
                role="customer",
                google_id=google_id,
            )
            user = self.repository.add(user)
        else:
            if not user.is_active:
                raise UserServiceError("User is not active", 403)
            if not user.google_id:
                user.google_id = google_id
                user = self.repository.update(user)
        
        from app.auth import create_access_token
        return {
            "access_token": create_access_token(user),
            "user": user.to_dict(),
        }
        
        

    def logout(self, token: str | None) -> None:
        if not token:
            raise UserServiceError("Missing token", 401)
        from app.auth import blacklist_token
        try:
            blacklist_token(token)
            return {"message": "Logged out successfully"}
        except Exception:
            raise UserServiceError("Invalid token", 401)
    
    def signup(self, data: dict) -> dict:
        payload = dict(data)
        payload["role"] = "customer"
        user = self.create_user(payload)
        created = self.repository.get_by_id(user["id"])
        from app.auth import create_access_token
        return {
            "access_token": create_access_token(created),
            "user": created.to_dict(),
        }

    def change_password(self, user_id: str, data: dict) -> dict:
        old_password = data.get("old_password") or ""
        new_password = data.get("new_password") or ""
        if not old_password or not new_password:
            raise UserServiceError("old_password and new_password are required")
        if len(new_password) < 6:
            raise UserServiceError("new_password must be at least 6 characters")
        user = self.repository.get_by_id(user_id)
        if not user:
            raise UserServiceError("User not found", 404)
        if not user.check_password(old_password):
            raise UserServiceError("Invalid credentials", 401)
        user.set_password(new_password)
        updated = self.repository.update(user)
        return updated.to_dict()

    def forgot_password(self, data: dict) -> dict:
        email = (data.get("email") or "").strip().lower()
        if not email:
            raise UserServiceError("email is required")

        generic = {"message": "If the email exists, a reset token was created"}
        user = self.repository.get_by_email(email)

        if not user or not user.is_active:
            return generic

        from flask import current_app
        from app.auth import create_reset_token
        from app.mail import MailError, send_mail

        token = create_reset_token(user)
        frontend = current_app.config.get("FRONTEND_URL") or ""
        resetlink = f"{frontend}/reset-password?token={token}"

        body=(
            f"Merhaba {user.name},\n\n"
            f"Şifre sıfırlama bağlantın (15 dakika geçerli):\n"
            f"{resetlink}\n\n"
        "Bu isteği sen yapmadıysan maili yok say."
        )

        try:
            send_mail(email, "Şifre Sıfırlama", body)
        except MailError as e:
            raise UserServiceError(e.message, e.status_code)
        return generic
    
    def reset_password(self, data: dict) -> dict:
        token = data.get("reset_token") or ""
        new_password = data.get("new_password") or ""
        if not token or not new_password:
            raise UserServiceError("reset_token and new_password are required")
        if len(new_password) < 6:
            raise UserServiceError("new_password must be at least 6 characters")
        import jwt
        from app.auth import decode_access_token
        try:
            payload = decode_access_token(token)
        except jwt.ExpiredSignatureError:
            raise UserServiceError("Reset token expired", 401)
        except jwt.InvalidTokenError:
            raise UserServiceError("Invalid reset token", 401)
        if payload.get("typ") != "reset":
            raise UserServiceError("Invalid reset token", 401)
        user = self.repository.get_by_id(payload.get("sub", ""))
        if not user or not user.is_active:
            raise UserServiceError("User not found", 404)
        user.set_password(new_password)
        self.repository.update(user)
        return {"message": "Password updated"}
    