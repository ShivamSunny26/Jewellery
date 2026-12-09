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
- deploy.py — safe forward-only migration runner used by Render before Uvicorn starts.
- seed.py — explicit, non-destructive first-admin bootstrap utility (manual local use only).

Run `alembic current` before changing an existing database. If it is already tracking the migration chain, apply new migrations with `alembic upgrade head` before starting the API. If the database was created before Alembic tracking was enabled, inspect its tables against the baseline first; only stamp the baseline revision (`alembic stamp 7c77ef4180df`) when those baseline tables are already present and correct, then run `alembic upgrade head`. Do not stamp or upgrade an existing production database blindly. `Base.metadata.create_all()` creates missing tables but does not add columns to existing tables.

Render starts the API with `python deploy.py && uvicorn main:app --host 0.0.0.0 --port $PORT`. The migration runner safely detects a complete pre-Alembic schema, stamps only the baseline revision, and then applies outstanding migrations. Partial or unknown schemas stop startup for manual review. API startup itself never calls `create_all()` or creates demo admin accounts.

For request lifecycle, conventions, and guidance on where to add functionality, read ARCHITECTURE.md.
