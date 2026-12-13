"""Public auth helpers for establishing an API-key session cookie."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Response, status
from pydantic import BaseModel, Field

from app.core.auth import (
    API_KEY_COOKIE,
    api_keys_match,
    auth_required,
    get_configured_api_key,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


class SessionPayload(BaseModel):
    api_key: str = Field(..., min_length=1)


@router.get("/status")
def auth_status():
    """Report whether the server requires an API key."""
    return {
        "auth_required": auth_required(),
        "cookie_name": API_KEY_COOKIE,
    }


@router.post("/session")
def create_session(payload: SessionPayload, response: Response):
    """Validate an API key and set an HttpOnly session cookie for same-origin UI calls."""
    expected = get_configured_api_key()
    if not expected:
        # Local-open mode: no cookie needed; acknowledge for UI simplicity.
        response.delete_cookie(API_KEY_COOKIE)
        return {"success": True, "auth_required": False}

    if not api_keys_match(payload.api_key.strip(), expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key.",
        )

    response.set_cookie(
        key=API_KEY_COOKIE,
        value=payload.api_key.strip(),
        httponly=True,
        samesite="lax",
        secure=False,  # Local HTTP + optional HTTPS tunnel; browser enforces origin.
        max_age=60 * 60 * 24 * 30,
        path="/",
    )
    return {"success": True, "auth_required": True}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(API_KEY_COOKIE, path="/")
    return {"success": True}
