from __future__ import annotations

from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, require_role
from app.core.config import get_settings
from app.db.models import (
    ActivityLog,
    Book,
    Category,
    Fine,
    IssuedBook,
    LoanStatus,
    Notification,
    Reservation,
    ReservationStatus,
    ReturnRecord,
    Role,
    User,
)
from app.db.session import get_db

router = APIRouter()
settings = get_settings()


class LoanRequest(BaseModel):
    book_id: int
    request_note: str = ""


class ReturnRequest(BaseModel):
    loan_id: int
    condition_notes: str = ""


class FinePaymentRequest(BaseModel):
    fine_id: int
    amount: float


class DirectIssueRequest(BaseModel):
    student_id: int
    book_id: int
    note: str = ""


@router.get("/catalog-meta")
def catalog_meta(db: Session = Depends(get_db)):
    categories = [row[0] for row in db.execute(select(Book.genre).distinct().order_by(Book.genre)).all()]
    top_authors = [row[0] for row in db.execute(select(Book.author).distinct().order_by(Book.author)).all()][:8]
    category_items = list(db.scalars(select(Category).order_by(Category.name)).all())
    return {
        "genres": categories,
        "authors": top_authors,
        "categories": [{"id": item.id, "name": item.name, "description": item.description} for item in category_items],
        "departments": [
            "Computer Science",
            "Electronics and Communication",
            "Mechanical Engineering",
            "Commerce",
            "Management Studies",
            "Humanities",
        ],
        "courses": ["B.Tech", "BCA", "MCA", "B.Com", "MBA", "BA"],
    }


@router.post("/issue-request")
def request_issue(payload: LoanRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != Role.student:
        raise HTTPException(status_code=403, detail="Only students can create issue requests")
    active_loans = db.scalar(
        select(func.count(IssuedBook.id)).where(IssuedBook.student_id == current_user.id, IssuedBook.status.in_([LoanStatus.requested, LoanStatus.issued, LoanStatus.overdue]))
    )
    if active_loans >= settings.max_books_per_student:
        raise HTTPException(status_code=400, detail="Book issue limit reached")

    book = db.get(Book, payload.book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    loan = IssuedBook(
        book_id=book.id,
        student_id=current_user.id,
        due_date=date.today() + timedelta(days=14),
        status=LoanStatus.requested,
        request_note=payload.request_note,
    )
    db.add(loan)
    db.add(Notification(user_id=current_user.id, title="Issue request created", message=f"Your request for '{book.title}' is pending librarian approval."))
    db.add(ActivityLog(user_id=current_user.id, action="issue_request", target_type="book", target_id=book.id, details={"title": book.title}))
    db.commit()
    return {"message": "Issue request submitted"}


@router.post("/issue-direct")
def issue_book_directly(
    payload: DirectIssueRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(Role.admin, Role.librarian)),
):
    student = db.get(User, payload.student_id)
    if not student or student.role != Role.student:
        raise HTTPException(status_code=404, detail="Student not found")
    active_loans = db.scalar(
        select(func.count(IssuedBook.id)).where(IssuedBook.student_id == student.id, IssuedBook.status.in_([LoanStatus.issued, LoanStatus.overdue]))
    ) or 0
    if active_loans >= settings.max_books_per_student:
        raise HTTPException(status_code=400, detail=f"Student can hold maximum {settings.max_books_per_student} books at a time")
    book = db.get(Book, payload.book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    if book.available_quantity <= 0:
        raise HTTPException(status_code=400, detail="Book is currently not available")
    loan = IssuedBook(
        book_id=book.id,
        student_id=student.id,
        librarian_id=current_user.id,
        issue_date=date.today(),
        due_date=date.today() + timedelta(days=7),
        status=LoanStatus.issued,
        request_note=payload.note,
    )
    book.available_quantity -= 1
    book.total_issues += 1
    db.add(loan)
    db.add(Notification(user_id=student.id, title="Book issued", message=f"'{book.title}' issued until {loan.due_date.isoformat()}"))
    db.add(ActivityLog(user_id=current_user.id, action="issue_direct", target_type="loan", target_id=None, details={"student": student.full_name, "book": book.title}))
    db.commit()
    db.refresh(loan)
    return {"message": "Book issued successfully", "loan_id": loan.id, "due_date": loan.due_date.isoformat(), "available_quantity": book.available_quantity}


@router.post("/issue/{loan_id}/approve")
def approve_issue(loan_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(Role.admin, Role.librarian))):
    loan = db.get(IssuedBook, loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan request not found")
    if loan.status != LoanStatus.requested:
        raise HTTPException(status_code=400, detail="Loan is not pending approval")
    if loan.book.available_quantity <= 0:
        raise HTTPException(status_code=400, detail="No copies currently available")
    loan.status = LoanStatus.issued
    loan.issue_date = date.today()
    loan.due_date = date.today() + timedelta(days=14)
    loan.librarian_id = current_user.id
    loan.book.available_quantity -= 1
    loan.book.total_issues += 1
    db.add(Notification(user_id=loan.student_id, title="Book issued", message=f"'{loan.book.title}' has been issued to you until {loan.due_date.isoformat()}."))
    db.add(ActivityLog(user_id=current_user.id, action="approve_issue", target_type="loan", target_id=loan.id, details={"book": loan.book.title}))
    db.commit()
    return {"message": "Issue approved"}


@router.post("/return")
def return_book(payload: ReturnRequest, db: Session = Depends(get_db), current_user: User = Depends(require_role(Role.admin, Role.librarian))):
    loan = db.get(IssuedBook, payload.loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    if loan.status not in [LoanStatus.issued, LoanStatus.overdue]:
        raise HTTPException(status_code=400, detail="Loan is not returnable")
    loan.status = LoanStatus.returned
    loan.returned_date = date.today()
    loan.book.available_quantity += 1
    overdue_days = max((loan.returned_date - loan.due_date).days, 0)
    fine_amount = overdue_days * settings.fine_per_day
    loan.fine_accrued = fine_amount
    if fine_amount > 0:
        fine = loan.fine or Fine(loan_id=loan.id)
        fine.amount = fine_amount
        fine.reason = f"Overdue by {overdue_days} days"
        fine.status = "pending" if fine_amount > 0 else "paid"
        db.add(fine)
    db.add(ReturnRecord(loan_id=loan.id, processed_by_id=current_user.id, condition_notes=payload.condition_notes))
    db.add(Notification(user_id=loan.student_id, title="Return completed", message=f"'{loan.book.title}' return processed. Fine: Rs {fine_amount:.0f}."))
    db.add(ActivityLog(user_id=current_user.id, action="return_book", target_type="loan", target_id=loan.id, details={"fine": fine_amount}))
    db.commit()
    return {"message": "Return processed", "fine_amount": fine_amount}


@router.post("/reserve/{book_id}")
def reserve_book(book_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != Role.student:
        raise HTTPException(status_code=403, detail="Only students can reserve books")
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    existing = db.scalar(select(Reservation).where(Reservation.book_id == book_id, Reservation.student_id == current_user.id, Reservation.status != ReservationStatus.cancelled))
    if existing:
        raise HTTPException(status_code=400, detail="Reservation already exists")
    current_max = db.scalar(select(func.max(Reservation.queue_position)).where(Reservation.book_id == book_id)) or 0
    reservation = Reservation(book_id=book_id, student_id=current_user.id, queue_position=current_max + 1, status=ReservationStatus.queued)
    db.add(reservation)
    db.add(Notification(user_id=current_user.id, title="Reservation confirmed", message=f"You are in queue position {reservation.queue_position} for '{book.title}'."))
    db.commit()
    return {"message": "Reservation created", "queue_position": reservation.queue_position}


@router.post("/fine/pay")
def pay_fine(payload: FinePaymentRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    fine = db.get(Fine, payload.fine_id)
    if not fine:
        fine = db.scalar(select(Fine).where(Fine.loan_id == payload.fine_id))
    if not fine:
        raise HTTPException(status_code=404, detail="Fine not found")
    if current_user.role == Role.student and fine.loan.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only pay your own fine")
    fine.paid_amount = min(fine.amount, fine.paid_amount + payload.amount)
    fine.status = "paid" if fine.paid_amount >= fine.amount else "partial"
    db.commit()
    return {"message": "Fine payment recorded", "status": fine.status, "paid_amount": fine.paid_amount}


@router.get("/loans")
def list_loans(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    stmt = select(IssuedBook).options(joinedload(IssuedBook.book), joinedload(IssuedBook.student), joinedload(IssuedBook.fine)).order_by(IssuedBook.created_at.desc())
    if current_user.role == Role.student:
        stmt = stmt.where(IssuedBook.student_id == current_user.id)
    loans = list(db.scalars(stmt).unique().all())
    for loan in loans:
        if loan.status == LoanStatus.issued and loan.due_date < date.today():
            loan.status = LoanStatus.overdue
        if loan.status == LoanStatus.overdue:
            overdue_days = max((date.today() - loan.due_date).days, 0)
            live_fine = overdue_days * settings.fine_per_day
            loan.fine_accrued = live_fine
            if loan.fine:
                loan.fine.amount = live_fine
                loan.fine.status = "pending" if live_fine > loan.fine.paid_amount else "paid"
            elif live_fine > 0:
                db.add(Fine(loan_id=loan.id, amount=live_fine, paid_amount=0.0, reason=f"Overdue by {overdue_days} days", status="pending"))
    db.commit()
    return {
        "items": [
            {
                "id": loan.id,
                "book_id": loan.book_id,
                "book_title": loan.book.title,
                "book_cover": loan.book.cover_image_url,
                "student_name": loan.student.full_name,
                "student_id": loan.student.student_id,
                "status": loan.status.value,
                "issue_date": loan.issue_date.isoformat(),
                "due_date": loan.due_date.isoformat(),
                "returned_date": loan.returned_date.isoformat() if loan.returned_date else None,
                "fine_amount": (loan.fine.amount - loan.fine.paid_amount) if loan.fine else loan.fine_accrued,
                "request_note": loan.request_note,
                "phone": loan.student.phone,
            }
            for loan in loans
        ]
    }


@router.get("/notifications")
def list_notifications(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    notifications = list(
        db.scalars(select(Notification).where(Notification.user_id == current_user.id).order_by(Notification.created_at.desc()).limit(10))
    )
    return {
        "items": [
            {
                "id": notification.id,
                "title": notification.title,
                "message": notification.message,
                "created_at": notification.created_at.isoformat(),
                "is_read": notification.is_read,
            }
            for notification in notifications
        ]
    }


@router.get("/reservations")
def list_reservations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    stmt = select(Reservation).options(joinedload(Reservation.book), joinedload(Reservation.student)).order_by(Reservation.created_at.desc())
    if current_user.role == Role.student:
        stmt = stmt.where(Reservation.student_id == current_user.id)
    reservations = list(db.scalars(stmt).unique().all())
    return {
        "items": [
            {
                "id": reservation.id,
                "book_id": reservation.book_id,
                "book_title": reservation.book.title,
                "student_name": reservation.student.full_name,
                "queue_position": reservation.queue_position,
                "status": reservation.status.value,
                "created_at": reservation.created_at.isoformat(),
            }
            for reservation in reservations
        ]
    }


@router.get("/dues")
def list_dues(db: Session = Depends(get_db), current_user: User = Depends(require_role(Role.admin, Role.librarian))):
    loans = list(
        db.scalars(
            select(IssuedBook).options(joinedload(IssuedBook.book), joinedload(IssuedBook.student), joinedload(IssuedBook.fine)).where(IssuedBook.status.in_([LoanStatus.issued, LoanStatus.overdue]))
        ).unique().all()
    )
    items = []
    for loan in loans:
        overdue_days = max((date.today() - loan.due_date).days, 0)
        if overdue_days <= 0:
            continue
        pending = max(overdue_days * settings.fine_per_day - (loan.fine.paid_amount if loan.fine else 0.0), 0.0)
        loan.status = LoanStatus.overdue
        loan.fine_accrued = pending
        if loan.fine:
            loan.fine.amount = overdue_days * settings.fine_per_day
            loan.fine.status = "pending" if pending > 0 else "paid"
        else:
            db.add(Fine(loan_id=loan.id, amount=overdue_days * settings.fine_per_day, paid_amount=0.0, reason=f"Overdue by {overdue_days} days", status="pending"))
        items.append(
            {
                "loan_id": loan.id,
                "student_name": loan.student.full_name,
                "student_id": loan.student.student_id,
                "phone": loan.student.phone,
                "book_title": loan.book.title,
                "due_date": loan.due_date.isoformat(),
                "days_overdue": overdue_days,
                "pending_rupees": round(pending, 2),
            }
        )
    db.commit()
    return {"items": items}
