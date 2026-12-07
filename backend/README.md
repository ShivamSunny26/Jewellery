# Backend

FastAPI service for the Shree Om Jewellers platform.

## Start locally

    python -m venv .venv
    # Windows PowerShell: .venv\Scripts\Activate.ps1
    # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    # Copy .env.example to .env and configure DATABASE_URL, JWT_SECRET, and CORS_ORIGINS.
    alembic upgrade head
    uvicorn main:app --reload

The API runs at http://localhost:8000. Open /docs for the generated OpenAPI reference.

## Project map

- main.py — application entry point, middleware, startup lifecycle, and router registration.
- app/core/ — configuration, database session, auth dependencies, security, and media storage.
- app/models/ — SQLAlchemy database models and relationships.
- app/schemas/ — Pydantic request and response models.
- app/crud/ — reusable database queries and persistence operations.
- app/routes/public/ — public/customer REST endpoints.
- app/routes/admin/ — authenticated admin REST endpoints.
- app/graphql/ — Strawberry GraphQL schema and homepage resolver.
- alembic/ — database migrations.
- tests/ — automated API tests.
- seed.py — initial data and seed-if-empty helpers.

Run `alembic upgrade head` whenever a new database migration is deployed. Production deployments must run this command against the configured database before starting the API; `Base.metadata.create_all()` does not alter columns in existing tables.

For request lifecycle, conventions, and guidance on where to add functionality, read ARCHITECTURE.md.
