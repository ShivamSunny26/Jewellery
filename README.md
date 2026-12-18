# Shree Om Jewellers

A mobile-first jewellery catalogue and shop-management platform for **Shree Om Jewellers**. Customers can explore the collection, view product details and 3D models, check gold and silver rates, save favourites, and contact the shop. Administrators manage catalogue and shop content through a separate protected admin application.

**Live Site:** https://jewellery-8xsu.vercel.app/

![Python](https://img.shields.io/badge/Python-Backend-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react&logoColor=20232A)

## Architecture

```mermaid
flowchart LR
    Customer[Customer website] --> API[FastAPI backend]
    Admin[Admin application] --> API
    API --> REST[REST endpoints]
    API --> GQL[GraphQL homepage query]
    REST --> DB[(PostgreSQL)]
    GQL --> DB
    API --> Media[Configured media storage]
```

> **Catalogue, not e-commerce:** there is no shopping cart, online checkout, payment processing, or delivery ordering. Product pages focus on **name, purity/carat, and approximate weight**; they do not display a selling price.

## Contents
- Applications
- Features
- Technology
- Repository layout
- How the applications work together
- Local development
- Environment variables
- Database and migrations
- API overview
- Testing and deployment

## Applications

| Application | Directory | Responsibility |
|---|---|---|
| Backend API | backend/ | FastAPI REST API, GraphQL homepage query, database, authentication, media |
| Customer website | frontend-customer/ | Public, mobile-first jewellery catalogue |
| Admin panel | frontend-admin/ | Protected shop-management interface and installable PWA |

Each application has its own dependencies and environment template. Each application directory contains a README with its file guide and setup instructions.

## Features

### Customer website
- Responsive, mobile-first layout.
- Homepage collections, categories, and admin-managed promotional banners.
- Browse and search visible ornaments.
- Ornament detail pages with photos and optional interactive 3D model.
- Product information includes purity/carat and approximate weight, not a customer-facing selling price.
- Current gold and silver rates and historical rate charts.
- Wishlist and recently viewed items stored in the browser.
- Enquiry form, shop information, and configurable WhatsApp/contact visibility.
- SEO metadata, sitemap, robots rules, and web app manifest.

### Admin panel
- Backend-authenticated login.
- Manage ornaments, photos, and optional 3D model files.
- Manage categories and homepage banners.
- Update gold and silver rates and review rate history.
- Review customer enquiries and update their status.
- Configure shop address, map, and WhatsApp visibility.
- Update administrator profile and password.
- Installable Progressive Web App. The app shell can be cached; protected operations and API data still require a network connection.

### Backend
- FastAPI REST endpoints for public and admin workflows.
- Strawberry GraphQL endpoint for aggregated customer homepage data.
- SQLAlchemy models and PostgreSQL database.
- Pydantic request/response validation.
- Cookie-based JWT admin authentication and password hashing.
- Local, Supabase Storage, or Cloudinary media storage (selected by configuration).
- Alembic migrations and pytest API tests.

## Technology

| Area | Technologies |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy 2, Pydantic 2 |
| Database | PostgreSQL, including Supabase-hosted PostgreSQL |
| API | REST + Strawberry GraphQL |
| Authentication | JWT in HTTP-only cookies, bcrypt password hashing |
| Customer UI | React 18, Vite, React Router, CSS |
| Admin UI | React 18, Vite, React Router, CSS |
| 3D viewing | model-viewer |
| Media | Local storage, Supabase Storage, or Cloudinary |

## Repository layout

Folders are grouped by application and responsibility. Add new code to the closest matching module instead of placing unrelated logic in an entry-point file.

### Backend — backend/
- app/core/ — configuration, database session, authentication dependencies, security, and storage.
- app/crud/ — reusable database queries and persistence operations.
- app/graphql/ — GraphQL types, resolvers, and router.
- app/models/ — SQLAlchemy tables and relationships.
- app/routes/admin/ — protected administrator endpoints.
- app/routes/public/ — public/customer endpoints.
- app/schemas/ — Pydantic request and response models.
- alembic/ — database migration history.
- tests/ — automated backend tests.
- main.py — FastAPI setup, middleware, lifecycle, and router registration.
- seed.py — explicit, non-destructive first-admin bootstrap utility (manual use only).

### Customer frontend — frontend-customer/
- src/pages/ — route-level customer screens.
- src/components/ — reusable customer UI components.
- src/context/ — shared React context/providers.
- src/lib/ — small reusable browser utilities.
- src/api.js — GraphQL/REST client and response normalization.
- src/App.jsx — routes and shared customer page shell.
- public/ — static assets and PWA manifest.

### Admin frontend — frontend-admin/
- src/pages/ — login, ornaments, categories, rates, banners, enquiries, shop settings, and account screens.
- src/components/ — reusable admin components.
- src/api.js — authenticated admin API client.
- src/App.jsx — admin routes, navigation, and authentication guard.
- src/index.css — shared admin theme and layout styles.
- public/ — icons, PWA manifest, and service worker.

### Where to make a change

| Change | Start here |
|---|---|
| Database table or relationship | backend/app/models/ |
| Request/response validation | backend/app/schemas/ |
| Database operation | backend/app/crud/ |
| Public API endpoint | backend/app/routes/public/ |
| Admin API endpoint | backend/app/routes/admin/ |
| Authentication, settings, or storage | backend/app/core/ |
| Aggregated homepage GraphQL data | backend/app/graphql/schema.py |
| Customer screen | frontend-customer/src/pages/ |
| Reusable customer component | frontend-customer/src/components/ |
| Admin screen | frontend-admin/src/pages/ |
| Admin routing/navigation | frontend-admin/src/App.jsx |
| Frontend API calls | The relevant frontend's src/api.js |

## How the applications work together

1. A React application sends a request to the FastAPI backend.
2. FastAPI validates request data with Pydantic schemas.
3. Route handlers call the matching CRUD module for database operations.
4. CRUD functions use SQLAlchemy models and the shared database session.
5. The customer homepage is aggregated through GraphQL at /graphql. Other customer and admin workflows use REST.
6. Uploaded media is stored by the configured provider. The database stores media URLs and related metadata.

Keep route handlers focused on HTTP concerns. Put reusable persistence logic in CRUD modules. Keep public and protected admin routes separate.

## Local development

### Prerequisites
- Python 3.10 or newer (use the version configured for your deployment).
- Node.js 18+ and npm.
- PostgreSQL (local or Supabase).

### 1. Backend

From the repository root:

    cd backend
    python -m venv .venv

Activate the environment:

    # Windows PowerShell
    .venv\Scripts\Activate.ps1

    # macOS / Linux
    source .venv/bin/activate

Install dependencies and create the environment file:

    pip install -r requirements.txt
    # Windows: copy .env.example .env
    # macOS/Linux: cp .env.example .env

Edit backend/.env. Set DATABASE_URL, JWT_SECRET, CORS_ORIGINS, PUBLIC_BASE_URL, and FRONTEND_BASE_URL. Add the credentials for the selected media provider. Apply migrations and start the API:

    alembic upgrade head
    uvicorn main:app --reload

The API is available at http://localhost:8000. Interactive API documentation is available at /docs and /redoc.

### 2. Customer website

In a separate terminal, from the repository root:

    cd frontend-customer
    npm install
    # Create .env from .env.example and set VITE_API_URL
    npm run dev

### 3. Admin panel

In another terminal, from the repository root:

    cd frontend-admin
    npm install
    # Create .env from .env.example and set VITE_API_URL
    npm run dev

For both frontends, set VITE_API_URL to the backend API base URL including /api/v1, for example http://localhost:8000/api/v1. Check each Vite configuration for its development port and proxy settings.

## Environment variables

Never commit real .env files, passwords, database URLs, JWT secrets, or storage API keys. The tracked .env.example files contain placeholders.

| Variable | Application | Purpose |
|---|---|---|
| DATABASE_URL | Backend | PostgreSQL connection |
| JWT_SECRET | Backend | Signs admin authentication tokens |
| CORS_ORIGINS | Backend | Allowed browser origins |
| PUBLIC_BASE_URL | Backend | Public API origin used for uploaded media links |
| FRONTEND_BASE_URL | Backend | Public customer website origin used by robots.txt and sitemap.xml |
| MEDIA_STORAGE_BACKEND | Backend | Selects local, Supabase, or Cloudinary storage |
| SUPABASE_URL, SUPABASE_KEY, SUPABASE_BUCKET | Backend | Supabase Storage configuration |
| CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET | Backend | Cloudinary configuration |
| VITE_API_URL | Both frontends | Backend API base URL, including /api/v1 |

See each .env.example file for all supported settings.

## Database and migrations

Run database commands from backend/.

    alembic upgrade head
    alembic revision --autogenerate -m "describe the schema change"

For a database created before Alembic tracking was introduced, verify that its schema matches the baseline before running alembic stamp head. Never stamp an unknown or mismatched database.

Application startup does not create tables or provision demo administrators. Render runs backend/deploy.py before Uvicorn starts. The migration runner safely stamps the baseline only when all baseline tables exist, then applies forward migrations. backend/seed.py is a manual, non-destructive first-admin utility for local setup; it never resets the database or inserts demo catalogue records.

## API overview

- REST API prefix: /api/v1
- GraphQL endpoint: /graphql
- Health checks: /health and versioned health routes.
- Public REST resources include categories, ornaments, rates, banners, enquiries, shop settings, and SEO endpoints.
- Admin REST resources include authentication/profile, ornaments/media, categories, rates, banners, enquiries, and shop settings. Admin endpoints require a valid admin session.

Use the running API's /docs page for exact active methods, parameters, and response schemas.

## Testing and production builds

Backend tests:

    cd backend
    pip install -r requirements.txt -r requirements-dev.txt
    pytest

Build the customer frontend:

    cd frontend-customer
    npm ci
    npm run build

Build the admin frontend:

    cd frontend-admin
    npm ci
    npm run build

Run the relevant tests and build commands after changing an application. A successful Git commit does not by itself mean that production deployment has completed.

## Deployment notes

- Deploy the backend with production environment variables and database connectivity configured.
- Deploy frontend-customer/ and frontend-admin/ as separate frontend projects, each with its matching folder as the project root.
- Set each frontend's VITE_API_URL to the deployed backend API base URL ending in /api/v1.
- Add both deployed frontend origins to backend CORS_ORIGINS.
- Configure secure cookies and a strong JWT_SECRET in production.
- Configure the selected media provider and verify uploads/deletions before release.
- Keep the two frontend deployment settings separate.

## License

This project is licensed under the MIT License. See LICENSE.
