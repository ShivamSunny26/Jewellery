from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer
import hashlib
import hmac
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.models import Admin

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_admin(
    request: Request, db: Session = Depends(get_db)
) -> Admin:
    token = request.cookies.get(settings.COOKIE_NAME)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    try:
        payload = decode_access_token(token)
        admin_id = int(payload.get("sub"))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session",
        )
    admin = db.query(Admin).filter(Admin.id == admin_id).first()
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin not found",
        )

    token_password_version = payload.get("pwd_ver")
    current_password_version = hashlib.sha256(
        admin.password_hash.encode("utf-8")
    ).hexdigest()
    if not token_password_version or not hmac.compare_digest(
        token_password_version, current_password_version
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session invalidated. Please log in again.",
        )
    return admin
