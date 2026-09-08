import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    JSON_SORT_KEYS = False
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "restoran")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "umut-ege.,!'^+5542684210ünver-samsun**.")
    JWT_EXPIRES_HOURS = os.getenv("JWT_EXPIRATION_TIME", 3600)
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")

class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
