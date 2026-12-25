"""Admin authentication, profile, and password endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.core.rate_limit import limiter
from app.core.security import create_access_token, hash_password, verify_password
from app.core.timeutils import utcnow
from app.models.models import Admin
from app.crud.admins import get_admin_by_username, update_admin
from app.schemas.admin_schemas import AdminProfileUpdate, PasswordChange
from app.schemas.schemas import AdminLogin, AdminProfile

router = APIRouter(prefix="/admin", tags=["admin-auth"])


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        domain=settings.COOKIE_DOMAIN,
        max_age=settings.JWT_EXPIRE_MINUTES * 60,
        path="/",
    )


@router.post("/login", response_model=AdminProfile)
def login(payload: AdminLogin, response: Response, request: Request, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    limiter.check(f"login:{client_ip}", limit=5, window_seconds=900)
    admin = get_admin_by_username(db, payload.username)
    if not admin or not verify_password(payload.password, admin.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    # The CSRF token is bound to the signed session and exposed only to the admin frontend.
    token, csrf_token = create_access_token(admin.id, admin.username, include_csrf=True)
    _set_session_cookie(response, token)
    response.headers["X-CSRF-Token"] = csrf_token
    response.headers["Cache-Control"] = "no-store"
    update_admin(db, admin, {"last_login_at": utcnow()})
    return admin


@router.get("/csrf")
def get_csrf_token(request: Request, response: Response, admin: Admin = Depends(get_current_admin)):
    """Return the CSRF token embedded in the authenticated, signed session."""
    from app.core.security import decode_access_token
    token = request.cookies.get(settings.COOKIE_NAME)
    payload = decode_access_token(token)
    response.headers["Cache-Control"] = "no-store"
    return {"csrf_token": payload.get("csrf")}


@router.post("/logout")
def logout(response: Response, admin: Admin = Depends(get_current_admin)):
    response.delete_cookie(
        settings.COOKIE_NAME, path="/", domain=settings.COOKIE_DOMAIN,
        secure=settings.COOKIE_SECURE, httponly=True, samesite=settings.COOKIE_SAMESITE,
    )
    response.headers["Cache-Control"] = "no-store"
    return {"ok": True}


@router.get("/me", response_model=AdminProfile)
def me(admin: Admin = Depends(get_current_admin)):
    return admin


@router.put("/me", response_model=AdminProfile)
def update_me(payload: AdminProfileUpdate, admin: Admin = Depends(get_current_admin), db: Session = Depends(get_db)):
    return update_admin(db, admin, {"full_name": payload.full_name})


@router.post("/change-password")
def change_password(payload: PasswordChange, request: Request, response: Response,
                    admin: Admin = Depends(get_current_admin), db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    limiter.check(f"chpwd:{client_ip}:{admin.id}", limit=5, window_seconds=900)
    if not verify_password(payload.current_password, admin.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
    if verify_password(payload.new_password, admin.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must differ from the current one")
    update_admin(db, admin, {"password_hash": hash_password(payload.new_password)})
    response.delete_cookie(
        settings.COOKIE_NAME, path="/", domain=settings.COOKIE_DOMAIN,
        secure=settings.COOKIE_SECURE, httponly=True, samesite=settings.COOKIE_SAMESITE,
    )
    response.headers["Cache-Control"] = "no-store"
    return {"ok": True, "reauthenticate": True}
