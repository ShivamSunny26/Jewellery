# Backend architecture

The backend is a FastAPI application with PostgreSQL/SQLAlchemy, Pydantic schemas, REST endpoints, and a Strawberry GraphQL endpoint.

## Directory guide

```text
backend/
├── app/
│   ├── core/             # Settings, database sessions, auth dependencies, security, storage
│   ├── models/           # SQLAlchemy table definitions and ORM relationships
│   ├── schemas/          # Pydantic request and response validation
│   ├── crud/             # Reusable database queries and persistence operations
│   ├── routes/
│   │   ├── admin/        # Authenticated admin REST endpoints
│   │   ├── public/       # Customer-facing REST endpoints
│   │   ├── health.py     # Root and API-prefixed health checks
│   │   └── shop_settings.py
│   └── graphql/          # Strawberry GraphQL schema and resolvers
├── alembic/              # Database migration history and configuration
├── tests/                # API and database tests
├── main.py               # Application setup and router registration
├── seed.py               # Explicit seed and safe seed-if-empty helpers
└── requirements.txt      # Runtime dependencies
```

## Request flow

1. A route receives the HTTP request and applies FastAPI validation, authentication, and status codes.
2. A Pydantic schema validates request data and describes the response.
3. The route calls a function in `app.crud` for reusable database reads/writes.
4. CRUD functions use SQLAlchemy models and the request-scoped database session.
5. The route returns the API response; it should not contain reusable SQL query logic.

## Where to add code

- New database table: add the SQLAlchemy model in `app/models/models.py` and create an Alembic migration.
- New request/response shape: add a Pydantic schema in `app/schemas/`.
- New database operation: add it to the matching file in `app/crud/`.
- New admin endpoint: add it under `app/routes/admin/`.
- New customer endpoint: add it under `app/routes/public/`.
- New authentication/configuration behavior: use `app/core/`.
- New aggregate homepage query: update `app/graphql/schema.py`.

## Important conventions

- Keep route handlers thin. Put reusable SQLAlchemy queries and commits in CRUD functions.
- Keep authentication checks on protected admin routers.
- Do not change existing public API paths or response fields without updating both frontends.
- Customer ornament responses expose name, purity/carat, and approximate weight; do not add a product price field.
- Keep media storage provider-specific behavior inside `app/core/storage.py`.
- Never call the destructive `seed()` helper during normal production startup. The lifespan uses `seed_if_empty()`, which skips populated databases.
- Health endpoints are available at both `/health`, `/ping`, `/keep-alive` and their `/api/v1` equivalents.
