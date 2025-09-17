import os
from dotenv import load_dotenv

# Detect environment (default = development)
FLASK_ENV = os.getenv("FLASK_ENV", "development")

# Pick the right .env file
if FLASK_ENV == "production":
    load_dotenv(".env.production")
else:
    load_dotenv(".env.development")


class BaseConfig:
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///chipukizi.db"
    )
    JWT_SECRET_KEY = os.getenv("JWT_SECRET", "super-secret-change-me")
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "./uploads")
    CORS_ORIGIN = os.getenv("CORS_ORIGIN", "http://localhost:5178")


class DevConfig(BaseConfig):
    DEBUG = True
    FLASK_ENV = "development"


class ProdConfig(BaseConfig):
    DEBUG = False
    FLASK_ENV = "production"
    # In production, enforce that env vars must exist
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]
    JWT_SECRET_KEY = os.environ["JWT_SECRET"]
