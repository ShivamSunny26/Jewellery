# Customer frontend

Public, mobile-first React website for browsing the Shree Om Jewellers catalogue.

## Start locally

    npm install
    # Copy .env.example to .env and set VITE_API_URL.
    npm run dev

Set VITE_API_URL to the backend API base URL, including /api/v1 (for example, http://localhost:8000/api/v1).

## Project map

- src/main.jsx — React entry point.
- src/App.jsx — customer routes, shared layout, and page-level providers.
- src/pages/ — route-level screens: Home, Category, Ornament Detail, Rates, Wishlist, Enquiry, Store Info, and Not Found.
- src/components/ — reusable UI: Header, BottomNav, OrnamentCard, 3D viewer, rate display, and WhatsApp action.
- src/context/ — shared React context, including aggregated homepage data.
- src/lib/ — small reusable browser utilities.
- src/api.js — GraphQL homepage request, REST requests, and response normalization.
- src/index.css, src/theme.css, and feature CSS files — application and component styles.
- public/ — static assets and web app manifest.

## Build

    npm run build
    npm run preview

The customer catalogue displays product name, purity/carat, and approximate weight. Do not add a customer-facing selling price or checkout flow without an explicit product requirement.
