from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import Role, User
from app.db.session import get_db

router = APIRouter()


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=2)
    department: str = "General"
    course: str = "B.Tech"
    student_id: str | None = None
    phone: str | None = None
    avatar_url: str | None = None
    preferred_language: str = "en"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class VerifyOtpRequest(BaseModel):
    email: EmailStr
    otp: str = Field(min_length=4, max_length=8)


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2)
    department: str | None = None
    course: str | None = None
    phone: str | None = None
    avatar_url: str | None = None
    preferred_language: str | None = None


class StudentCreateRequest(BaseModel):
    full_name: str = Field(min_length=2)
    department: str
    class_name: str = "General"
    phone: str
    email: EmailStr | None = None
    avatar_url: str | None = None


class StudentDeleteRequest(BaseModel):
    admin_password: str


def build_library_card(user: User) -> dict:
    code = user.student_id or f"LIB-{user.id:05d}"
    return {
        "card_number": f"ALOS-{code}",
        "member_name": user.full_name,
        "department": user.department,
        "student_id": user.student_id,
        "phone": user.phone,
        "email": user.email,
        "avatar_url": user.avatar_url,
        "status": "active" if user.is_active else "inactive",
        "issued_on": user.created_at.date().isoformat(),
        "valid_till": f"{datetime.utcnow().year + 4}-03-31",
    }


def generate_student_id(db: Session, department: str) -> str:
    initials = "".join(token[0] for token in department.split() if token).upper()[:3] or "LIB"
    next_number = (db.scalar(select(func.count(User.id)).where(User.role == Role.student)) or 0) + 1
    year_code = datetime.utcnow().strftime("%y")
    return f"{initials}-{year_code}{next_number:04d}"


@router.post("/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    department = f"{payload.department} / {payload.course}".strip()
    student_id = payload.student_id or generate_student_id(db, payload.department)

    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name,
        role=Role.student,
        department=department,
        student_id=student_id,
        phone=payload.phone,
        avatar_url=payload.avatar_url,
        preferred_language=payload.preferred_language,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "student_id": user.student_id,
        "library_card": build_library_card(user),
        "verification": {
            "email_status": "pending_demo_verification",
            "otp": "2026",
            "message": "Student registered. Use demo OTP 2026 to simulate email validation.",
        },
        "message": "Registration complete.",
    }


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(str(user.id), {"role": user.role.value, "email": user.email})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
            "department": user.department,
            "student_id": user.student_id,
            "avatar_url": user.avatar_url,
            "preferred_language": user.preferred_language,
        },
    }


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "OTP generated for demo mode", "otp": "2026", "generated_at": datetime.utcnow().isoformat()}


@router.post("/verify-otp")
def verify_otp(payload: VerifyOtpRequest):
    if payload.otp != "2026":
        raise HTTPException(status_code=400, detail="Invalid OTP")
    return {"message": "OTP verified", "reset_token": "demo-reset-token"}


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role.value,
        "department": current_user.department,
        "student_id": current_user.student_id,
        "preferred_language": current_user.preferred_language,
        "phone": current_user.phone,
        "avatar_url": current_user.avatar_url,
        "library_card": build_library_card(current_user),
    }


@router.put("/profile")
def update_profile(payload: ProfileUpdateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    changes = payload.model_dump(exclude_none=True)
    if "department" in changes or "course" in changes:
        department = changes.get("department") or current_user.department.split("/")[0].strip()
        course = changes.get("course") or (current_user.department.split("/")[1].strip() if "/" in current_user.department else "General")
        current_user.department = f"{department} / {course}"
        changes.pop("department", None)
        changes.pop("course", None)
    for field, value in changes.items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return {
        "message": "Profile updated successfully",
        "user": {
            "id": current_user.id,
            "email": current_user.email,
            "full_name": current_user.full_name,
            "role": current_user.role.value,
            "department": current_user.department,
            "student_id": current_user.student_id,
            "phone": current_user.phone,
            "avatar_url": current_user.avatar_url,
            "preferred_language": current_user.preferred_language,
        },
        "library_card": build_library_card(current_user),
    }


@router.get("/users")
def list_users(
    role: Role | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(Role.admin, Role.librarian)),
):
    stmt = select(User).order_by(User.created_at.desc())
    if role:
        stmt = stmt.where(User.role == role)
    users = list(db.scalars(stmt).all())
    return {
        "items": [
            {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role.value,
                "department": user.department,
                "student_id": user.student_id,
                "phone": user.phone,
                "is_active": user.is_active,
                "active_books": len([loan for loan in user.loans if loan.status.value in {"issued", "overdue"}]),
                "pending_dues": round(sum((loan.fine.amount - loan.fine.paid_amount) if loan.fine else loan.fine_accrued for loan in user.loans), 2),
                "created_at": user.created_at.isoformat(),
                "avatar_url": user.avatar_url,
                "library_card": build_library_card(user),
            }
            for user in users
        ]
    }


@router.post("/students")
def create_student(
    payload: StudentCreateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(Role.admin, Role.librarian)),
):
    email = payload.email or f"{payload.full_name.lower().replace(' ', '.')}@student.local"
    existing = db.scalar(select(User).where(User.email == email))
    if existing:
        raise HTTPException(status_code=400, detail="Student email already exists")
    student_id = generate_student_id(db, payload.department)
    user = User(
        email=email,
        hashed_password=hash_password("Student@123"),
        full_name=payload.full_name,
        role=Role.student,
        department=f"{payload.department} / {payload.class_name}",
        student_id=student_id,
        phone=payload.phone,
        avatar_url=payload.avatar_url,
        preferred_language="en",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {
        "message": "Student created successfully",
        "student": {
            "id": user.id,
            "full_name": user.full_name,
            "student_id": user.student_id,
            "phone": user.phone,
            "department": user.department,
            "email": user.email,
            "avatar_url": user.avatar_url,
            "created_at": user.created_at.isoformat(),
            "active_books": 0,
            "pending_dues": 0,
            "role": user.role.value,
            "is_active": user.is_active,
            "library_card": build_library_card(user),
        },
    }


@router.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    payload: StudentDeleteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(Role.admin)),
):
    if not verify_password(payload.admin_password, current_user.hashed_password):
        raise HTTPException(status_code=403, detail="Admin password is incorrect")
    student = db.get(User, student_id)
    if not student or student.role != Role.student:
        raise HTTPException(status_code=404, detail="Student not found")
    active_loans = [loan for loan in student.loans if loan.status.value in {"issued", "overdue", "requested"}]
    if active_loans:
        raise HTTPException(status_code=400, detail="Student has active library transactions. Return or close them before deleting.")
    for notification in list(student.notifications):
        db.delete(notification)
    for reservation in list(student.reservations):
        db.delete(reservation)
    for review in list(student.reviews):
        db.delete(review)
    for favorite in list(student.favorites):
        db.delete(favorite)
    for activity in list(student.activity_logs):
        db.delete(activity)
    db.delete(student)
    db.commit()
    return {"message": "Student deleted successfully"}
