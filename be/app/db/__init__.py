from pymongo import MongoClient
from pymongo.database import Database

_client: MongoClient | None = None
_db: Database | None = None


def init_db(uri: str, db_name: str) -> Database:
    global _client, _db
    _client = MongoClient(uri)
    _db = _client[db_name]
    _db.users.create_index("email", unique=True)
    _db.categories.create_index("name", unique=True)
    _db.products.create_index("name", unique=True)
    _db.products.create_index("category_id")
    return _db


def get_db() -> Database:
    if _db is None:
        raise RuntimeError("Database is not initialized")
    return _db


def close_db() -> None:
    global _client, _db
    if _client is not None:
        _client.close()
    _client = None
    _db = None
