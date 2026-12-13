"""Shared pytest fixtures for Tallus API tests."""

from __future__ import annotations

import pytest

from app.core.db import init_db


@pytest.fixture(scope="session", autouse=True)
def _ensure_database_schema():
    """TestClient may not run FastAPI startup events; ensure schema exists."""
    init_db()
