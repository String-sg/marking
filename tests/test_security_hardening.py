import asyncio
import json
import sys
from pathlib import Path

import pytest
from fastapi import HTTPException, Request
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def client():
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


def test_cors_defaults_are_explicit_not_wildcard():
    from app.core.config import get_cors_allow_origins

    origins = get_cors_allow_origins()
    assert origins
    assert "*" not in origins
    assert any("localhost" in origin for origin in origins)


def test_cors_env_override(monkeypatch):
    from app.core.config import get_cors_allow_origins

    monkeypatch.setenv("CORS_ALLOW_ORIGINS", "https://app.example.edu,http://localhost:8250,*")
    origins = get_cors_allow_origins()
    assert origins == ["https://app.example.edu", "http://localhost:8250"]


def test_health_remains_public(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200


def test_auth_status_public(client):
    resp = client.get("/api/auth/status")
    assert resp.status_code == 200
    data = resp.json()
    assert "auth_required" in data


def test_localhost_open_without_api_key(client, monkeypatch):
    monkeypatch.delenv("TALLUS_API_KEY", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)
    # TestClient uses host "testclient", treated as loopback for local/dev.
    resp = client.get("/api/assignments")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_api_key_required_when_configured(monkeypatch):
    monkeypatch.setenv("TALLUS_API_KEY", "test-secret-key-123")
    from app.main import app

    with TestClient(app) as c:
        denied = c.get("/api/assignments")
        assert denied.status_code == 401

        ok = c.get(
            "/api/assignments",
            headers={"Authorization": "Bearer test-secret-key-123"},
        )
        assert ok.status_code == 200

        ok_header = c.get(
            "/api/assignments",
            headers={"X-API-Key": "test-secret-key-123"},
        )
        assert ok_header.status_code == 200


def test_session_cookie_unlocks_api(monkeypatch):
    monkeypatch.setenv("TALLUS_API_KEY", "cookie-secret-xyz")
    from app.main import app

    with TestClient(app) as c:
        bad = c.post("/api/auth/session", json={"api_key": "wrong"})
        assert bad.status_code == 401

        session = c.post("/api/auth/session", json={"api_key": "cookie-secret-xyz"})
        assert session.status_code == 200
        assert session.json()["success"] is True

        listed = c.get("/api/assignments")
        assert listed.status_code == 200


def test_non_loopback_without_api_key_fails_closed(monkeypatch):
    monkeypatch.delenv("TALLUS_API_KEY", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)

    from app.core.auth import require_api_auth

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/api/assignments",
        "raw_path": b"/api/assignments",
        "query_string": b"",
        "headers": [],
        "client": ("203.0.113.10", 12345),
        "server": ("192.168.1.5", 8250),
    }
    request = Request(scope)

    with pytest.raises(HTTPException) as excinfo:
        asyncio.run(require_api_auth(request))
    assert excinfo.value.status_code == 401


def test_upload_credentials_rejects_invalid_and_oversized(client, monkeypatch):
    monkeypatch.delenv("TALLUS_API_KEY", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)

    bad_json = client.post(
        "/api/google/upload-credentials",
        files={"file": ("client_secret.json", b'{"nope": true}', "application/json")},
    )
    assert bad_json.status_code == 400

    bad_ext = client.post(
        "/api/google/upload-credentials",
        files={"file": ("client_secret.txt", b"{}", "text/plain")},
    )
    assert bad_ext.status_code == 400

    huge = b"{" + (b"a" * (65 * 1024)) + b"}"
    too_big = client.post(
        "/api/google/upload-credentials",
        files={"file": ("client_secret.json", huge, "application/json")},
    )
    assert too_big.status_code == 400

    valid = {
        "installed": {
            "client_id": "abc.apps.googleusercontent.com",
            "client_secret": "secret",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    }
    ok = client.post(
        "/api/google/upload-credentials",
        files={
            "file": (
                "client_secret.json",
                json.dumps(valid).encode("utf-8"),
                "application/json",
            )
        },
    )
    assert ok.status_code == 200
    assert ok.json()["success"] is True


def test_upload_credentials_requires_auth_when_api_key_set(monkeypatch):
    monkeypatch.setenv("TALLUS_API_KEY", "upload-guard-key")
    from app.main import app

    valid = {
        "installed": {
            "client_id": "abc.apps.googleusercontent.com",
            "client_secret": "secret",
        }
    }
    payload = {
        "file": (
            "client_secret.json",
            json.dumps(valid).encode("utf-8"),
            "application/json",
        )
    }

    with TestClient(app) as c:
        denied = c.post("/api/google/upload-credentials", files=payload)
        assert denied.status_code == 401

        allowed = c.post(
            "/api/google/upload-credentials",
            files=payload,
            headers={"Authorization": "Bearer upload-guard-key"},
        )
        assert allowed.status_code == 200


def test_oauth_callback_path_is_public_even_with_api_key(monkeypatch):
    monkeypatch.setenv("TALLUS_API_KEY", "oauth-public-check")
    from app.main import app

    with TestClient(app) as c:
        # Missing code still reaches the handler (400), not auth (401).
        resp = c.get("/api/google/oauth2callback")
        assert resp.status_code == 400
