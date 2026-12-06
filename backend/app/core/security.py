"""Password hashing and JWT access-token helpers."""
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from app.core.config import settings

def hash_password(password: str) -> str:
    """Hash a password with bcrypt before it is stored in the database."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(password: str, password_hash: str) -> bool:
    """Safely compare a submitted password with its stored bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False

def create_access_token(subject: int, username: str) -> str:
    """Create a signed JWT containing the admin ID, username, and expiry."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    payload = {"sub": str(subject), "username": username, "exp": expire}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

def decode_access_token(token: str):
    """Verify a JWT signature and expiry, returning its decoded claims."""
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
