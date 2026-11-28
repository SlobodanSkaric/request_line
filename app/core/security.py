from pwdlib import PasswordHash
import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, UTC
from typing import Any

import jwt

from app.core.config import get_settings

password_hasher = PasswordHash.recommended()


def hash_password(plain: str) -> str:
    return password_hasher.hash(plain)


def verify_password(plain:str, hashed_password:str) -> bool:
    return password_hasher.verify(plain, hashed_password)

def create_access_token(*, user_id: uuid.UUID, role: str, expires_delta: timedelta | None = None) -> str:
    settings = get_settings()
    expire=datetime.now(UTC) + (expires_delta if expires_delta is not None else timedelta(minutes=settings.access_token_expire_minutes))
    payload = {
        'sub': str(user_id),
        'role': role,
        "type": "access",
        'exp': expire,
    }

    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)

def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    payload =  jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Not a valid access token")
    return payload

def generate_refresh_token() -> str:
    return secrets.token_urlsafe(32)

def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

def refresh_token_expires_at() -> datetime:
    settings = get_settings()
    return datetime.now(UTC) + timedelta(minutes=settings.refresh_token_expire_minutes)