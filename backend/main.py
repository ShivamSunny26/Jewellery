"""Application entry point for the Shree Om Jwellers API.

This module wires middleware, lifecycle hooks, routers, GraphQL, and static files.
Reusable database operations live in app.crud; shared infrastructure lives in app.core.
"""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import Base, engine
from app.graphql.schema import graphql_router
from app.routes import health
from app.routes.admin import (
    admin_auth, admin_banners, admin_categories, admin_enquiries,
    admin_media, admin_ornaments, admin_rates, admin_stats,
)
from app.routes.public import (
    public_banners, public_categories, public_enquiries, public_ornaments,
    public_rates, public_seo,
)
from app.routes import shop_settings
from seed import seed_if_empty

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database metadata and seed only an empty database."""
    try:
        Base.metadata.create_all(bind=engine)
        seed_if_empty()
        print("Database initialized successfully.")
    except Exception as exc:
        # Keep the process available for health checks if the database is
        # temporarily unreachable; database-backed endpoints will fail clearly.
        print(f"WARNING: Database not available at startup: {exc}")
        print("Server will start but DB-dependent endpoints need database connectivity.")
    yield


app = FastAPI(title="Shree Om Jwellers API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers(request, call_next):
    """Attach browser security headers to every HTTP response."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "img-src 'self' data: blob: https://fastapi.tiangolo.com https://*.supabase.co https://res.cloudinary.com; "
        "media-src 'self' https://*.supabase.co blob:; "
        "model-src 'self' https://*.supabase.co blob:; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net; "
        "script-src 'self' 'unsafe-inline' https://unpkg.com https://cdn.jsdelivr.net; "
        "font-src 'self' https://fonts.gstatic.com https://cdn.jsdelivr.net; "
        "connect-src 'self' https://jewellery-ctnt.onrender.com https://*.supabase.co"
    )
    return response


# Health routes are mounted at both the root and versioned API prefix so
# uptime monitors can continue using /api/v1/keep-alive.
app.include_router(health.router)
app.include_router(health.router, prefix=API_PREFIX)
app.include_router(graphql_router, prefix="/graphql")

# Public/customer routes.
app.include_router(public_seo.router)
app.include_router(shop_settings.router, prefix=API_PREFIX)
app.include_router(public_categories.router, prefix=API_PREFIX)
app.include_router(public_banners.router, prefix=API_PREFIX)
app.include_router(public_ornaments.router, prefix=API_PREFIX)
app.include_router(public_rates.router, prefix=API_PREFIX)
app.include_router(public_enquiries.router, prefix=API_PREFIX)

# Protected admin routes.
app.include_router(admin_auth.router, prefix=API_PREFIX)
app.include_router(admin_banners.router, prefix=API_PREFIX)
app.include_router(admin_ornaments.router, prefix=API_PREFIX)
app.include_router(admin_media.router, prefix=API_PREFIX)
app.include_router(admin_categories.router, prefix=API_PREFIX)
app.include_router(admin_rates.router, prefix=API_PREFIX)
app.include_router(admin_enquiries.router, prefix=API_PREFIX)
app.include_router(admin_stats.router, prefix=API_PREFIX)

# Local storage is served by FastAPI; cloud storage is served by its provider.
if settings.MEDIA_STORAGE_BACKEND != "supabase":
    settings.MEDIA_STORAGE_PATH.mkdir(parents=True, exist_ok=True)
    app.mount("/media", StaticFiles(directory=str(settings.MEDIA_STORAGE_PATH)), name="media")

# Optional SPA hosting for deployments that package the customer frontend here.
FRONTEND_DIST = Path(
    os.getenv(
        "FRONTEND_DIST_PATH",
        str(Path(__file__).resolve().parent.parent / "frontend" / "dist"),
    )
)
if FRONTEND_DIST.is_dir():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend-assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str):
        """Serve static assets or fall back to the SPA entry point."""
        if full_path.startswith(
            ("api/", "graphql", "media/", "docs", "redoc", "openapi.json",
             "health", "ping", "keep")
        ):
            raise HTTPException(status_code=404, detail="Not Found")
        candidate = (FRONTEND_DIST / full_path).resolve()
        try:
            if candidate.is_file() and candidate.is_relative_to(FRONTEND_DIST.resolve()):
                return FileResponse(candidate)
        except ValueError:
            # Reject path traversal attempts and let the SPA fallback handle
            # the request as an application route.
            pass
        return FileResponse(FRONTEND_DIST / "index.html")
