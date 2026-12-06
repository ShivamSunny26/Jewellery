"""Shared FastAPI dependencies, including the authenticated-admin guard."""
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.models import Admin
from app.crud.admins import get_admin_by_id

bearer_scheme = HTTPBearer(auto_error=False)

def get_current_admin(request: Request, db: Session = Depends(get_db)) -> Admin:
    """Validate the admin session cookie and return the matching admin record."""
    token = request.cookies.get(settings.COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    try:
        payload = decode_access_token(token)
        admin_id = int(payload.get("sub"))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session") from exc
    admin = get_admin_by_id(db, admin_id)
    if admin is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admin not found")
    return admin
