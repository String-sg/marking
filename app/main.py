from pathlib import Path
from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import PROCESSED_DIR, get_cors_allow_origins
from app.core.auth import require_api_auth
from app.core.db import init_db
from app.core.ollama_client import ollama_client
from app.api import assignments, students, submissions, grading, reports, google_classroom, auth as auth_api

app = FastAPI(
    title="Tallus - Assessment & Analytics",
    version="1.0.0",
    description="Privacy-First Local AI Marking & Feedback Workflow"
)

# Explicit CORS allowlist (configurable via CORS_ALLOW_ORIGINS). No wildcard + credentials.
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_allow_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-API-Key", "Accept"],
)

# Public auth helpers (session cookie for the same-origin UI)
app.include_router(auth_api.router)

# Protect all data/API routers at the router level
_api_auth = [Depends(require_api_auth)]
app.include_router(assignments.router, dependencies=_api_auth)
app.include_router(students.router, dependencies=_api_auth)
app.include_router(submissions.router, dependencies=_api_auth)
app.include_router(grading.router, dependencies=_api_auth)
app.include_router(reports.router, dependencies=_api_auth)
app.include_router(google_classroom.router, dependencies=_api_auth)

# Mount static asset directories
static_dir = Path(__file__).resolve().parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
app.mount("/data/processed", StaticFiles(directory=str(PROCESSED_DIR)), name="processed_data")

@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/api/health")
def health_check():
    ollama_status = ollama_client.check_health()
    return {
        "status": "online",
        "ollama": ollama_status
    }

@app.get("/api/health/workload")
def workload_check():
    workload = ollama_client.get_workload_status()
    return workload

@app.get("/")
def serve_index():
    index_file = static_dir / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "Tallus API is running."}

@app.get("/favicon.ico", include_in_schema=False)
def serve_favicon():
    favicon_file = static_dir / "favicon.ico"
    if favicon_file.exists():
        return FileResponse(favicon_file, headers={"Cache-Control": "no-cache, must-revalidate"})
    return FileResponse(static_dir / "logo.png")
