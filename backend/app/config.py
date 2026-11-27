"""Application configuration loaded from environment variables."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Centralized configuration for Scheme Saathi AI backend."""

    PORT = int(os.getenv("PORT", "5000"))
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    CORS_ORIGINS = [
        origin.strip().rstrip("/")
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]

    _raw_db_path = os.getenv("DATABASE_PATH", "scheme_saathi.db")
    DATABASE_PATH = (
        _raw_db_path
        if os.path.isabs(_raw_db_path)
        else str(BASE_DIR / _raw_db_path)
    )

    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini").strip().lower()
    LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
    LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite").strip()
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/")
    LLM_TIMEOUT_SECONDS = int(os.getenv("LLM_TIMEOUT_SECONDS", "25"))

