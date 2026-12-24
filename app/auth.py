"""Signed player bearer tokens for the API boundary.

The identity provider is expected to issue tokens in ``player-id.signature`` form;
only trusted server-side code with OWNER_HASH_SALT can create signatures.
"""

import hashlib
import hmac
import os
from collections.abc import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.domain.clock import system_clock_ms

bearer_scheme = HTTPBearer(auto_error=False)
Clock = Callable[[], int]


def create_player_bearer_token(
    player_id: str, expires_at_utc_ms: int, secret: str, clock: Clock = system_clock_ms
) -> str:
    if not player_id or len(player_id) > 128:
        raise ValueError("player_id must contain 1 to 128 characters")
    if type(expires_at_utc_ms) is not int or expires_at_utc_ms <= clock():
        raise ValueError("expires_at_utc_ms must be a future integer timestamp")
    if len(secret) < 32:
        raise ValueError("token signing secret must contain at least 32 characters")
    signed_value = f"{player_id}.{expires_at_utc_ms}"
    signature = hmac.new(
        secret.encode(), signed_value.encode(), hashlib.sha256
    ).hexdigest()
    return f"{signed_value}.{signature}"


def verify_player_bearer_token(
    token: str,
    secret: str,
    clock: Clock = system_clock_ms,
) -> str | None:
    player_id, expiry, supplied_signature = (
        token.rsplit(".", 2) if token.count(".") >= 2 else ("", "", "")
    )
    if (
        not player_id
        or len(player_id) > 128
        or not expiry.isdecimal()
        or len(supplied_signature) != 64
    ):
        return None
    expires_at_utc_ms = int(expiry)
    if expires_at_utc_ms <= clock():
        return None
    signed_value = f"{player_id}.{expires_at_utc_ms}"
    expected_signature = hmac.new(
        secret.encode(), signed_value.encode(), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(supplied_signature, expected_signature):
        return None
    return player_id


async def authenticated_player_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> str:
    secret = os.getenv("OWNER_HASH_SALT")
    if not secret or len(secret) < 32:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="player authentication is not configured",
        )
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="bearer authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    player_id = verify_player_bearer_token(credentials.credentials, secret)
    if player_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return player_id
