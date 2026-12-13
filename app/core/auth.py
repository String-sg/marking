"""API authentication helpers for Tallus.

When ``TALLUS_API_KEY`` (or ``API_KEY``) is set, protected routes require a
matching Bearer token, ``X-API-Key`` header, cookie, or ``api_key`` query.

When no key is configured, only loopback clients are allowed (local/dev and
TestClient). Non-local deployments without a key fail closed.
"""

from __future__ import annotations

import hmac
import os
from typing import Optional

from fastapi import HTTPException, Request, status

API_KEY_COOKIE = "tallus_api_key"
API_KEY_HEADER = "X-API-Key"

# Paths that remain reachable without an API key (OAuth redirect + auth helpers).
PUBLIC_API_PATHS = frozenset(
    {
        "/api/health",
        "/api/health/workload",
        "/api/auth/status",
        "/api/auth/session",
        "/api/auth/logout",
        "/api/google/oauth2callback",
    }
)


def get_configured_api_key() -> str:
    """Return the configured API key, or empty string if unset."""
    return (os.getenv("TALLUS_API_KEY") or os.getenv("API_KEY") or "").strip()


def auth_required() -> bool:
    return bool(get_configured_api_key())


def is_loopback_host(host: Optional[str]) -> bool:
    if not host:
        return False
    normalized = host.strip().lower().strip("[]")
    return normalized in {"127.0.0.1", "::1", "localhost", "testclient"}


def is_loopback_client(request: Request) -> bool:
    client = request.client
    if client is None:
        return False
    return is_loopback_host(client.host)


def extract_provided_api_key(request: Request) -> Optional[str]:
    authorization = request.headers.get("Authorization")
    if authorization:
        scheme, _, value = authorization.partition(" ")
        if scheme.lower() == "bearer" and value.strip():
            return value.strip()

    header_key = request.headers.get(API_KEY_HEADER)
    if header_key and header_key.strip():
        return header_key.strip()

    cookie_key = request.cookies.get(API_KEY_COOKIE)
    if cookie_key and cookie_key.strip():
        return cookie_key.strip()

    query_key = request.query_params.get("api_key")
    if query_key and query_key.strip():
        return query_key.strip()

    return None


def api_keys_match(provided: str, expected: str) -> bool:
    if not provided or not expected:
        return False
    if len(provided) != len(expected):
        # compare_digest requires equal length; keep False without leaking length via timing of True.
        return False
    return hmac.compare_digest(provided, expected)


def is_public_api_path(path: str) -> bool:
    normalized = path.rstrip("/") or "/"
    if normalized in PUBLIC_API_PATHS:
        return True
    # Also accept the rare trailing-slash variant of each public path.
    return any(normalized == public.rstrip("/") for public in PUBLIC_API_PATHS)


async def require_api_auth(request: Request) -> None:
    """Router-level dependency: enforce API key or localhost-only open access."""
    if is_public_api_path(request.url.path):
        return

    expected = get_configured_api_key()
    provided = extract_provided_api_key(request)

    if expected:
        if provided and api_keys_match(provided, expected):
            return
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide Authorization: Bearer <TALLUS_API_KEY>.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Fail closed away from loopback when no key is configured.
    if is_loopback_client(request):
        return

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=(
            "Authentication required for non-local access. "
            "Set TALLUS_API_KEY in the environment and send it as a Bearer token."
        ),
        headers={"WWW-Authenticate": "Bearer"},
    )
