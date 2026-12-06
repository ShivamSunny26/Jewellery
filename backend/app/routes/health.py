"""Health and keep-alive endpoints used by uptime monitors and deployments."""
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    """Return a simple health status without requiring a database connection."""
    return {"status": "ok"}


@router.get("/ping")
def ping():
    """Return a pong response for lightweight connectivity checks."""
    return {"message": "pong"}


@router.get("/keep-alive")
def keep_alive():
    """Keep the service reachable for external uptime monitors."""
    return {"status": "ok"}
