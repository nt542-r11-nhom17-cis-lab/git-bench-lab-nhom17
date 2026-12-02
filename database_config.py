"""Database and service configuration supplied by the runtime."""
import os

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = int(os.environ.get("DB_PORT", "5432"))
AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")
GITHUB_PAT_TOKEN = os.environ.get("GITHUB_PAT_TOKEN")
