# Backend architecture guide

The backend is the API and data layer for the Shree Om Jewellers customer website and admin panel. It provides REST endpoints, an aggregated GraphQL homepage query, authentication, database persistence, and media storage.

## Directory responsibilities

- app/core/ — shared infrastructure: settings, database sessions, authentication, security, and media storage.
- app/crud/ — reusable database reads, writes, and persistence operations.
- app/graphql/ — Strawberry GraphQL types, resolvers, and router.
- app/models/ — SQLAlchemy tables, columns, and relationships.
- app/routes/admin/ — protected administrator API route handlers.
- app/routes/public/ — public/customer API route handlers.
- app/routes/health.py — health and keep-alive endpoints.
- app/schemas/ — Pydantic request/response validation.
- alembic/ — database migration configuration and revisions.
- tests/ — API and database tests.
- main.py — FastAPI application, middleware, lifecycle, and router registration.
- seed.py — initial data and safe seed-if-empty helpers.

## Request lifecycle

1. **Entry point:** main.py creates the FastAPI application, configures middleware, and registers REST and GraphQL routers.
2. **Route:** a route handler receives the request and applies HTTP-level concerns such as authentication, status codes, and dependencies.
3. **Schema:** Pydantic validates incoming data and defines the response shape.
4. **CRUD:** route handlers call the matching module in app/crud/ for database operations.
5. **Model:** CRUD functions query or update SQLAlchemy models using the request-scoped database session.
6. **Response:** FastAPI serializes the response using the declared response model where configured.

GraphQL uses Strawberry types and resolvers in app/graphql/schema.py. The homepage query gathers customer homepage data in one request. The GraphQL layer must follow the same public-data rules as the REST endpoints.

## Where to put a change

| Change | Location |
|---|---|
| Environment variable or application setting | app/core/config.py |
| Database engine/session/dependency | app/core/database.py |
| Authentication dependency or token security | app/core/deps.py, app/core/security.py |
| Media provider behavior | app/core/storage.py |
| SQLAlchemy table or relationship | app/models/ |
| Request or response validation | app/schemas/ |
| Reusable database operation | Matching module in app/crud/ |
| Public REST endpoint | app/routes/public/ |
| Admin REST endpoint | app/routes/admin/ |
| Health check | app/routes/health.py |
| Aggregated homepage GraphQL fields | app/graphql/schema.py |
| Database schema migration | alembic/versions/ |
| Automated API test | tests/ |

## Conventions

- Keep route handlers focused on HTTP concerns; place reusable database operations in CRUD modules.
- Use the shared database dependency/session rather than creating unrelated sessions inside route handlers.
- Keep public and admin endpoints separated. Protect every admin operation that reads or changes private shop data.
- Keep request/response schemas explicit. Do not expose internal model fields accidentally.
- Preserve existing API paths and response fields unless both frontends are updated in the same change.
- Customer ornament data should expose catalogue details such as name, purity/carat, approximate weight, and media. Do not introduce customer-facing selling-price fields.
- Keep provider-specific upload and deletion logic inside app/core/storage.py.
- Use Alembic revisions for schema changes. Do not modify an already-applied migration to represent a new schema change.
- Startup uses safe seed-if-empty behavior. Never run destructive seed/reset operations against a production database.
- Keep secrets in environment variables; never commit real credentials.

## API entry points

- REST: /api/v1
- GraphQL: /graphql
- Health: /health and versioned health routes
- OpenAPI documentation: /docs (when enabled)

For exact active endpoints and schemas, use the running application's OpenAPI document.
