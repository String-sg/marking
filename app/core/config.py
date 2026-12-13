import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = DATA_DIR / "reports"
GOOGLE_DIR = DATA_DIR / "google"
GOOGLE_CLIENT_SECRET_PATH = GOOGLE_DIR / "client_secret.json"
GOOGLE_TOKEN_PATH = GOOGLE_DIR / "token.json"
DB_PATH = DATA_DIR / "marker.db"

# Ensure runtime directories exist
for directory in [DATA_DIR, UPLOADS_DIR, PROCESSED_DIR, REPORTS_DIR, GOOGLE_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Ollama Local Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_VISION_MODEL = os.getenv("OLLAMA_VISION_MODEL", "qwen3.8:latest")
DEFAULT_TEXT_MODEL = os.getenv("OLLAMA_TEXT_MODEL", "qwen3.8:latest")

# Context Window Settings (Optimized for fast inference & zero VRAM overflow)
DEFAULT_OCR_NUM_CTX = int(os.getenv("OLLAMA_OCR_NUM_CTX", "8192"))
DEFAULT_GRADING_NUM_CTX = int(os.getenv("OLLAMA_GRADING_NUM_CTX", "4096"))
OLLAMA_GRADING_WORKERS = int(os.getenv("OLLAMA_GRADING_WORKERS", "1"))

# Server Config
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8250"))

# Security — CORS allowlist (comma-separated). Never use "*" with credentials.
_DEFAULT_CORS_ORIGINS = (
    f"http://localhost:{PORT},"
    f"http://127.0.0.1:{PORT},"
    "http://localhost:3000,"
    "http://127.0.0.1:3000"
)


def get_cors_allow_origins() -> list[str]:
    """Explicit CORS origin allowlist from CORS_ALLOW_ORIGINS or localhost defaults."""
    raw = os.getenv("CORS_ALLOW_ORIGINS", "").strip()
    if not raw:
        raw = _DEFAULT_CORS_ORIGINS
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    # Reject wildcard — incompatible with credentialed/cross-site hardening.
    return [origin for origin in origins if origin != "*"]


# API auth key (optional on localhost; required for non-local / fail-closed deploys)
# Prefer TALLUS_API_KEY; API_KEY is accepted as an alias.
TALLUS_API_KEY = (os.getenv("TALLUS_API_KEY") or os.getenv("API_KEY") or "").strip()
