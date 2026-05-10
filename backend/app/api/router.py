from fastapi import APIRouter

from app.api.routes import assistant, auth, books, dashboard, health, library

api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(books.router, prefix="/books", tags=["books"])
api_router.include_router(library.router, prefix="/library", tags=["library"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(assistant.router, prefix="/assistant", tags=["assistant"])
