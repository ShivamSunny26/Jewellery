# Admin frontend

Protected React application for managing the Shree Om Jewellers catalogue and shop content. The admin application is also configured as an installable Progressive Web App.

## Start locally

    npm install
    # Copy .env.example to .env and set VITE_API_URL.
    npm run dev

Set VITE_API_URL to the backend API base URL, including /api/v1 (for example, http://localhost:8000/api/v1).

## Project map

- src/main.jsx — React entry point.
- src/App.jsx — route definitions, shared navigation, session checks, and authentication guard.
- src/pages/ — login, ornaments, ornament editing, categories, rates, banners, enquiries, shop settings, and account screens.
- src/components/ — reusable admin components, including PWA install control and chart.
- src/api.js — authenticated API client and admin endpoint methods.
- src/index.css — shared admin layout, theme, and page styles.
- public/manifest.webmanifest — PWA metadata.
- public/sw.js — app-shell service worker. It must not cache private API responses or authentication data.
- public/ — icons and install assets.

## Build

    npm run build
    npm run preview

The admin interface requires a working backend connection for login and management actions. Offline support is limited to the cached application shell.
