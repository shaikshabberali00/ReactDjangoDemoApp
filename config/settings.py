"""Minimal Django settings. No database is used: products live in memory, so no migrations are needed."""
import os

SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
DEBUG = os.getenv("DEBUG", "true").lower() == "true"
ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if h.strip()]
API_KEY = os.getenv("API_KEY", "demo-key-123")  # used by GET /api/protected

INSTALLED_APPS = ["api"]
MIDDLEWARE = []
ROOT_URLCONF = "config.urls"
DATABASES = {}
USE_TZ = True
