"""Shared FastAPI dependencies, including authenticated-admin and CSRF guards."""
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.models import Admin
from app.crud.admins import get_admin_by_id


def get_current_admin(request: Request, db: Session = Depends(get_db)) -> Admin:
    token = request.cookies.get(settings.COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    try:
        payload = decode_access_token(token)
        admin_id = int(payload.get("sub"))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session") from exc

    # Cookie-authenticated mutations require both a trusted Origin and a session-bound CSRF token.
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        origin = request.headers.get("origin")
        if settings.ENV == "production" and not origin:
            raise HTTPException(status_code=403, detail="Missing request origin")
        if origin and origin.rstrip("/") not in settings.CORS_ORIGINS:
            raise HTTPException(status_code=403, detail="Untrusted request origin")
        supplied = request.headers.get("x-csrf-token")
        expected = payload.get("csrf")
        if not supplied or not expected or not __import__("hmac").compare_digest(supplied, expected):
            raise HTTPException(status_code=403, detail="CSRF validation failed")

    admin = get_admin_by_id(db, admin_id)
    if admin is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admin not found")
    return admin
