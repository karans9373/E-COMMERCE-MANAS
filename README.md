# Velora Luxe Commerce

Velora is a premium, production-style full-stack e-commerce experience designed to look and feel like a real funded startup product rather than a template demo. The project includes a luxury React storefront, admin analytics, seller dashboard surfaces, PWA support, premium motion design, and a Node/Express commerce API scaffold with Mongo-ready models.

## What’s Included

- Premium React + Tailwind + Framer Motion storefront
- Dark/light theme with glassmorphism and custom motion system
- Shop, product, cart, checkout, wishlist, user dashboard, admin dashboard, order tracking, seller dashboard, and legal/content pages
- Smart search suggestions, quick preview modal, related products, recently viewed, save-for-later, coupon logic, and PDF invoice export
- AI concierge chat widget, live purchase toast, newsletter capture, and currency/language controls
- PWA assets with manifest, service worker, and installable shell
- Node.js + Express backend scaffold with JWT auth helpers, Razorpay/Stripe demo endpoints, rate limiting, Helmet, and MongoDB model definitions
- Python helper script for generating a JSON seed catalog

## Stack

- Frontend: React, TypeScript, Tailwind CSS, Framer Motion, Recharts, jsPDF, Vite
- Backend: Node.js, Express.js, JWT, Helmet, express-rate-limit, Mongoose
- Database Target: MongoDB
- Payments: Razorpay + Stripe integration hooks
- Extra tooling: Python seed generator

## Project Structure

- `frontend/`: premium storefront and dashboards
- `backend-node/`: Node/Express commerce API scaffold
- `scripts/generate_dummy_catalog.py`: helper to emit sample catalog JSON for backend seeding
- `backend/`: previous Python backend retained in the repo and left untouched

## Frontend Setup

```powershell
cd frontend
Copy-Item .env.example .env -Force
npm install
npm run dev
```

Frontend runs on `http://127.0.0.1:5173`

## Backend Setup

```powershell
cd backend-node
Copy-Item .env.example .env -Force
npm install
npm run dev
```

Backend runs on `http://127.0.0.1:5000`

Health check: `GET /api/health`

## Demo Surfaces

- Email login and OTP UX are wired with demo fallback responses
- Google OAuth button is scaffolded for backend integration
- Razorpay and Stripe init actions return demo gateway status unless real credentials are supplied
- Storefront data gracefully falls back to rich local seed data if the backend is offline

## Verification

```powershell
cd frontend
npm run build
```

Verified on `2026-05-12`: frontend production build succeeds.

## Deployment Notes

- Frontend is deployment-ready for Vercel or Netlify
- Backend is deployment-ready for Render after installing `backend-node` dependencies and setting environment variables
- Set `VITE_API_BASE_URL` in the frontend host to your deployed backend URL ending with `/api`
- Set `MONGODB_URI`, `JWT_SECRET`, `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `STRIPE_SECRET_KEY`, and `GOOGLE_CLIENT_ID` before production release
