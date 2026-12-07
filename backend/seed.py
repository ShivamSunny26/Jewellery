"""Explicit, non-destructive first-admin bootstrap utility.

Never drops tables, inserts demo products, or creates default credentials.
Run manually after Alembic migrations with SEED_ADMIN_USERNAME and
SEED_ADMIN_PASSWORD set in the local environment.
"""
import os
import sys

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.models import Admin


def create_first_admin() -> None:
    if settings.ENV == "production":
        raise RuntimeError("Use the secured local admin-creation workflow for production.")
    username = os.getenv("SEED_ADMIN_USERNAME", "").strip()
    password = os.getenv("SEED_ADMIN_PASSWORD", "")
    full_name = os.getenv("SEED_ADMIN_FULL_NAME", "").strip() or None
    if not username or len(password) < 12:
        raise RuntimeError(
            "Set SEED_ADMIN_USERNAME and SEED_ADMIN_PASSWORD (at least 12 characters)."
        )

    db = SessionLocal()
    try:
        if db.query(Admin).first():
            raise RuntimeError("An administrator already exists; no changes were made.")
        db.add(Admin(
            username=username,
            password_hash=hash_password(password),
            full_name=full_name,
        ))
        db.commit()
        print(f"Created initial administrator account: {username}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] != "--create-first-admin":
        raise SystemExit("Usage: python seed.py --create-first-admin")
    create_first_admin()
