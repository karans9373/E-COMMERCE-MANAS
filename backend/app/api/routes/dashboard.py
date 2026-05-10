from __future__ import annotations

from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import ActivityLog, Book, FavoriteBook, Fine, IssuedBook, LoanStatus, Notification, Reservation, Role, User
from app.db.session import get_db

router = APIRouter()


@router.get("/overview")
def overview(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    total_books = db.scalar(select(func.count(Book.id))) or 0
    total_titles = db.scalar(select(func.count(func.distinct(Book.id)))) or 0
    issued_books = db.scalar(select(func.count(IssuedBook.id)).where(IssuedBook.status.in_([LoanStatus.issued, LoanStatus.overdue]))) or 0
    returned_books = db.scalar(select(func.count(IssuedBook.id)).where(IssuedBook.status == LoanStatus.returned)) or 0
    pending_fines = db.scalar(select(func.coalesce(func.sum(Fine.amount - Fine.paid_amount), 0)).where(Fine.status != "paid")) or 0
    total_students = db.scalar(select(func.count(User.id)).where(User.role == Role.student)) or 0
    total_librarians = db.scalar(select(func.count(User.id)).where(User.role == Role.librarian)) or 0
    total_admins = db.scalar(select(func.count(User.id)).where(User.role == Role.admin)) or 0
    low_stock_books = db.scalar(select(func.count(Book.id)).where(Book.available_quantity <= 2)) or 0
    unavailable_books = db.scalar(select(func.count(Book.id)).where(Book.available_quantity == 0)) or 0

    loans = list(db.scalars(select(IssuedBook)).all())
    status_counts = Counter([loan.status.value for loan in loans])
    popular_books = db.execute(select(Book.title, Book.total_issues, Book.average_rating).order_by(Book.total_issues.desc(), Book.average_rating.desc()).limit(5)).all()
    activity = list(db.scalars(select(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(8)).all())
    notifications = list(db.scalars(select(Notification).where(Notification.user_id == current_user.id).order_by(Notification.created_at.desc()).limit(5)).all())
    pending_approvals = db.scalar(select(func.count(IssuedBook.id)).where(IssuedBook.status == LoanStatus.requested)) or 0
    total_reservations = db.scalar(select(func.count(Reservation.id))) or 0
    active_users = db.scalar(select(func.count(User.id)).where(User.is_active.is_(True))) or 0

    student_snapshot = {
        "active_loans": db.scalar(select(func.count(IssuedBook.id)).where(IssuedBook.student_id == current_user.id, IssuedBook.status.in_([LoanStatus.issued, LoanStatus.overdue]))) or 0,
        "wishlist_count": db.scalar(select(func.count(FavoriteBook.id)).where(FavoriteBook.user_id == current_user.id)) or 0,
        "reservations": db.scalar(select(func.count(Reservation.id)).where(Reservation.student_id == current_user.id)) or 0,
        "pending_fines": db.scalar(
            select(func.coalesce(func.sum(Fine.amount - Fine.paid_amount), 0)).join(IssuedBook, Fine.loan_id == IssuedBook.id).where(IssuedBook.student_id == current_user.id)
        )
        or 0,
    }
    category_usage = db.execute(select(Book.genre, func.sum(Book.total_issues)).group_by(Book.genre).order_by(func.sum(Book.total_issues).desc()).limit(5)).all()

    return {
        "brand": {
            "name": "Aether Library OS",
            "tagline": "Modern smart library operations for Indian educational institutions",
            "institution": "National Academic Resource Centre",
        },
        "user": {
            "name": current_user.full_name,
            "role": current_user.role.value,
            "department": current_user.department,
        },
        "stats": {
            "total_books": total_books,
            "total_titles": total_titles,
            "issued_books": issued_books,
            "returned_books": returned_books,
            "pending_fines": float(pending_fines),
            "total_students": total_students,
            "total_librarians": total_librarians,
            "total_admins": total_admins,
            "pending_approvals": pending_approvals,
            "total_reservations": total_reservations,
            "active_users": active_users,
            "low_stock_books": low_stock_books,
            "unavailable_books": unavailable_books,
        },
        "status_breakdown": [{"name": name.title(), "value": count} for name, count in status_counts.items()],
        "popular_books": [{"title": title, "issues": issues, "rating": rating} for title, issues, rating in popular_books],
        "activity_logs": [
            {
                "action": item.action,
                "target_type": item.target_type,
                "details": item.details,
                "created_at": item.created_at.isoformat(),
            }
            for item in activity
        ],
        "notifications": [
            {"title": item.title, "message": item.message, "created_at": item.created_at.isoformat(), "is_read": item.is_read}
            for item in notifications
        ],
        "student_snapshot": student_snapshot,
        "operations": {
            "seat_capacity": 320,
            "occupied_seats": 248,
            "digital_assets": 1260,
            "today_visitors": 184,
            "reservation_queue": total_reservations,
            "fine_per_day": 20,
            "issue_limit": 3,
        },
        "reports": [
            {"name": "Daily circulation report", "format": "PDF", "status": "ready"},
            {"name": "Monthly fine collection", "format": "XLSX", "status": "scheduled"},
            {"name": "Inventory ageing summary", "format": "PDF", "status": "ready"},
        ],
        "charts": {
            "weekly_issues": [
                {"label": "Mon", "issues": 12, "returns": 9},
                {"label": "Tue", "issues": 18, "returns": 11},
                {"label": "Wed", "issues": 14, "returns": 13},
                {"label": "Thu", "issues": 22, "returns": 16},
                {"label": "Fri", "issues": 27, "returns": 20},
                {"label": "Sat", "issues": 19, "returns": 14},
            ],
            "monthly_activity": [
                {"label": "Jan", "issues": 186, "returns": 164},
                {"label": "Feb", "issues": 172, "returns": 158},
                {"label": "Mar", "issues": 221, "returns": 201},
                {"label": "Apr", "issues": 248, "returns": 225},
                {"label": "May", "issues": 267, "returns": 244},
            ],
            "fine_collection": [
                {"label": "Jan", "amount": 4200},
                {"label": "Feb", "amount": 3600},
                {"label": "Mar", "amount": 5100},
                {"label": "Apr", "amount": 4700},
                {"label": "May", "amount": 6200},
            ],
            "active_users": [
                {"label": "Week 1", "count": 420},
                {"label": "Week 2", "count": 446},
                {"label": "Week 3", "count": 468},
                {"label": "Week 4", "count": 492},
            ],
            "department_usage": [
                {"department": "Computer Science", "loans": 41},
                {"department": "Management", "loans": 22},
                {"department": "Design", "loans": 17},
                {"department": "Civil", "loans": 10},
            ],
            "category_demand": [{"label": genre, "value": loans or 0} for genre, loans in category_usage],
        },
    }


@router.get("/reports")
def reports():
    return {
        "reports": [
            {"name": "Issue Report", "format": "PDF", "description": "Circulation, approvals, and delays by date range."},
            {"name": "Fine Report", "format": "PDF", "description": "Outstanding dues, recovery status, and overdue patterns."},
            {"name": "Inventory Report", "format": "PDF", "description": "Trending books, recently added titles, and low-stock alerts."},
            {"name": "Student Activity Report", "format": "PDF", "description": "Reading history, wishlist behavior, and reservation demand."},
        ]
    }
