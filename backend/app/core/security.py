"""Password hashing and signed admin access-token helpers."""
from datetime import datetime, timedelta, timezone
import secrets

import bcrypt
import jwt

from app.core.config import settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_access_token(subject: int, username: str, include_csrf: bool = False):
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    payload = {"sub": str(subject), "username": username, "exp": expire, "iat": datetime.now(timezone.utc)}
    csrf_token = secrets.token_urlsafe(32) if include_csrf else None
    if csrf_token:
        payload["csrf"] = csrf_token
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return (token, csrf_token) if include_csrf else token


def decode_access_token(token: str):
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
