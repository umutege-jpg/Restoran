from datetime import datetime, timedelta, timezone
from functools import wraps
import uuid
from app.db import get_db
import jwt
from flask import current_app, g, jsonify, request
from app.db.user_repository import UserRepository


def create_access_token(user) -> str:
    payload = {
        "sub": user.id,
        "name": user.name,
        "email":user.email,
        "role": user.role,
        "iss": "restoran-api",
        "jti": str(uuid.uuid4()),
        "typ": "access",
        "exp": datetime.now(timezone.utc)
        + timedelta(hours=current_app.config["JWT_EXPIRES_HOURS"]),
        "iat":datetime.now(timezone.utc),
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")

def decode_access_token(token: str) -> dict:
    return jwt.decode(token,
    current_app.config["JWT_SECRET_KEY"],
    algorithms=["HS256"],
    )

def _extract_token() -> str | None:
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    return header.removeprefix("Bearer ").strip() or None

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = _extract_token()
        if not token:
            return jsonify({"error": "Unauthorized"}), 401
        try:
            payload = decode_access_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        if payload.get("typ") != "access":
            return jsonify({"error": "Invalid token"}), 401
        if is_token_blacklisted(payload.get("jti")):
            return jsonify({"error": "Token revoked"}), 401

        user_id = payload["sub"]
        user = UserRepository().get_by_id(user_id)
        if not user or not user.is_active:
            return jsonify({"error": "Unauthorized"}), 401
        
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper

def roles_required(*roles):
    def decorator(fn):
        @wraps(fn) 
        @login_required
        def wrapper(*args, **kwargs):
            if g.current_user.role not in roles:
                return jsonify({"error": "Forbidden"}), 403  
            return fn(*args, **kwargs)
        return wrapper
    return decorator

def create_reset_token(user) -> str:
    payload = {
        "sub": user.id,
        "typ": "reset",
        "jti": str(uuid.uuid4()),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")

def is_token_blacklisted(jti: str | None) -> bool:
    if not jti:
        return True
    return get_db().token_blacklist.find_one({"jti": jti}) is not None

def blacklist_token(token: str) -> None:
    payload = decode_access_token(token)
    exp = payload.get("exp")
    get_db().token_blacklist.insert_one(
        {
            "jti": payload["jti"],
            "expires_at": datetime.fromtimestamp(exp, timezone.utc) if exp else None,
        }
    )

