"""Настройки из переменных окружения (в Docker приходят из compose / .env)."""
import os

DB_URL = os.environ.get("DATABASE_URL", "sqlite:///./hr.db")
API_KEY = os.environ.get("API_KEY", "dev-key")
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))
