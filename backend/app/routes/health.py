"""Liveness and database-readiness endpoints for the deployment platform."""
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text

from app.core.database import engine

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    """Liveness check: confirms that the API process is responding."""
    return {"status": "ok"}


@router.get("/ready")
def readiness():
    """Readiness check: confirms that the database accepts a simple query."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not ready",
        ) from exc
    return {"status": "ready", "database": "ok"}


@router.get("/ping")
def ping():
    """Return a pong response for lightweight connectivity checks."""
    return {"message": "pong"}


@router.get("/keep-alive")
def keep_alive():
    """Keep the service reachable for external uptime monitors."""
    return {"status": "ok"}
