# Aether Library OS

A premium AI-powered Library Management System built with React, Tailwind CSS, Framer Motion, FastAPI, SQLAlchemy, JWT authentication, and MySQL-ready deployment support.

## Highlights

- Cinematic landing page with premium dark/light theme
- Role-based authentication for admin, librarian, and student
- AI smart search with fuzzy ranking, recommendations, and chatbot responses
- Book issuing, return tracking, reservation queues, fines, wishlist, and notifications
- Analytics dashboard with charts, activity logs, and popular book insights
- Docker-ready architecture with separate frontend and backend services

## Tech Stack

- Frontend: React, TypeScript, Tailwind CSS, Framer Motion, Recharts, Vite
- Backend: FastAPI, SQLAlchemy ORM, Pydantic, JWT auth
- Database: MySQL-ready configuration with SQLite local fallback

## Seeded Demo Accounts

- Admin: `admin@aetherlibrary.com` / `Admin@123`
- Librarian: `librarian@aetherlibrary.com` / `Library@123`
- Student: `student@aetherlibrary.com` / `Student@123`
- Demo OTP: `2026`

## Local Setup

```powershell
.\infra\setup_windows.ps1
Copy-Item .env.example .env -Force
```

Start the backend:

```powershell
.\infra\start_backend.ps1
```

Start the frontend:

```powershell
.\infra\start_frontend.ps1
```

Frontend: `http://127.0.0.1:5173`

Backend docs: `http://127.0.0.1:8000/docs`

## Important Endpoints

- `POST /api/v1/auth/login`
- `GET /api/v1/dashboard/overview`
- `GET /api/v1/books`
- `GET /api/v1/books/smart-search`
- `POST /api/v1/library/issue-request`
- `POST /api/v1/library/reserve/{book_id}`
- `POST /api/v1/assistant/chat`

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest backend\tests
cd frontend
npm run build
```

## Deployment Notes

- Set `MYSQL_URL` in `.env` for MySQL production deployment
- Backend is ready for Render or any Docker-friendly Python host
- Frontend is ready for Netlify deployment using the root `netlify.toml`
- Set `VITE_API_BASE_URL` in Netlify to your deployed backend URL with `/api/v1`
- For Render backend deploys in this mixed repo, use `backend/requirements-render.txt` instead of the full `requirements.txt`
- Default local development uses SQLite through `DATABASE_URL`
