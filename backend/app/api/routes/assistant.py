from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Book, Notification, User
from app.db.session import get_db

router = APIRouter()


class AssistantRequest(BaseModel):
    message: str


@router.post("/chat")
def chat(payload: AssistantRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    message = payload.message.lower()
    books = list(db.scalars(select(Book)).all())
    suggestions = [book for book in books if message in book.title.lower() or any(tag in message for tag in book.tags)]
    top = suggestions[:3] if suggestions else books[:3]
    reply = (
        "I can help with search, availability, and recommendations. "
        f"For '{payload.message}', I suggest {', '.join(book.title for book in top)}."
    )
    if "availability" in message and top:
        reply += f" '{top[0].title}' currently has {top[0].available_quantity} copies available."
    if "fine" in message:
        reply += " You can review due amounts from the student dashboard notifications and fines card."

    notifications = list(db.scalars(select(Notification).where(Notification.user_id == current_user.id)).all())
    return {
        "reply": reply,
        "recommendations": [
            {
                "title": book.title,
                "author": book.author,
                "available_quantity": book.available_quantity,
                "rating": book.average_rating,
            }
            for book in top
        ],
        "context": {"notification_count": len(notifications), "user_role": current_user.role.value},
    }
