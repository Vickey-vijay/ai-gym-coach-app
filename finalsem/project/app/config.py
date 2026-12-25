"""Runtime configuration for the local coach application."""

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = PROJECT_ROOT.parents[1]
ENV_FILE = REPOSITORY_ROOT / ".env"
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"
APP_LOG = PROJECT_ROOT / "app.log"
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "profile.sqlite3"
DEFAULT_MODEL = "gemini-3.1-flash-lite"

load_dotenv(ENV_FILE)


def resolve_model(value: str | None) -> str:
    """Use GEMINI_MODEL from the .env file when it is set, otherwise the default model."""
    return (value or "").strip() or DEFAULT_MODEL


MODEL_NAME = resolve_model(os.getenv("GEMINI_MODEL"))


def gemini_api_key() -> str:
    """Return the configured key without logging or exposing it."""
    return os.getenv("GEMINI_API_KEY", "").strip()
