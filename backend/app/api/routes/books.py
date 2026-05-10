from __future__ import annotations

from difflib import SequenceMatcher

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, require_role
from app.db.models import ActivityLog, Book, BookAsset, Category, FavoriteBook, Reservation, Review, Role, User
from app.db.session import get_db

router = APIRouter()


class BookPayload(BaseModel):
    title: str
    subtitle: str | None = None
    author: str
    isbn: str
    publisher: str
    genre: str
    rack_number: str
    quantity: int = Field(ge=1)
    available_quantity: int = Field(ge=0)
    description: str
    cover_image_url: str
    language: str = "English"
    publication_year: int = 2025
    pages: int = 200
    tags: list[str] = Field(default_factory=list)
    ai_summary: str = ""
    category_id: int


class ReviewPayload(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = ""


class StockTogglePayload(BaseModel):
    available: bool


def book_to_dict(book: Book, user_id: int | None = None) -> dict:
    wishlist_user_ids = {favorite.user_id for favorite in book.favorites}
    reservation_count = len(book.reservations)
    popularity_score = round(min(((book.total_issues * 1.8) + (book.average_rating * 12) + reservation_count * 4) / 10, 99), 1)
    return {
        "id": book.id,
        "title": book.title,
        "subtitle": book.subtitle,
        "author": book.author,
        "isbn": book.isbn,
        "publisher": book.publisher,
        "genre": book.genre,
        "rack_number": book.rack_number,
        "shelf_location": book.rack_number,
        "quantity": book.quantity,
        "available_quantity": book.available_quantity,
        "availability_status": "Available" if book.available_quantity > 0 else "Reserved Queue",
        "stock_label": f"{book.available_quantity}/{book.quantity}",
        "format": book.format.value,
        "language": book.language,
        "publication_year": book.publication_year,
        "pages": book.pages,
        "cover_image_url": book.cover_image_url,
        "description": book.description,
        "tags": book.tags,
        "average_rating": round(book.average_rating, 2),
        "ratings_count": book.ratings_count,
        "total_issues": book.total_issues,
        "popularity_score": popularity_score,
        "ai_summary": book.ai_summary,
        "category": book.category.name if book.category else None,
        "notes": [{"name": asset.asset_name, "type": asset.asset_type, "url": asset.asset_url} for asset in book.notes],
        "barcode_value": book.isbn,
        "qr_code_value": f"BOOK-{book.id}-{book.isbn}",
        "reservation_count": reservation_count,
        "active_loans": len([loan for loan in book.loans if loan.status.value in {"issued", "overdue"}]),
        "reviews": [
            {
                "user": review.user.full_name,
                "rating": review.rating,
                "comment": review.comment,
                "created_at": review.created_at.isoformat(),
            }
            for review in book.reviews[:3]
        ],
        "is_favorite": user_id in wishlist_user_ids if user_id else False,
    }


def search_score(book: Book, query: str) -> float:
    haystack = " ".join([book.title, book.author, book.genre, book.publisher, " ".join(book.tags)]).lower()
    query_lower = query.lower()
    token_bonus = 0.35 if query_lower in haystack else 0.0
    fuzzy = SequenceMatcher(None, query_lower, haystack[: max(len(query_lower), 1) * 8]).ratio()
    popularity = min(book.total_issues / 100, 0.2)
    rating = min(book.average_rating / 25, 0.2)
    return round(token_bonus + fuzzy + popularity + rating, 3)


@router.get("")
def list_books(
    query: str | None = Query(default=None),
    category: str | None = None,
    available_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Book).options(
        joinedload(Book.category),
        joinedload(Book.notes),
        joinedload(Book.reviews).joinedload(Review.user),
        joinedload(Book.favorites),
        joinedload(Book.reservations),
    )
    if category:
        stmt = stmt.join(Book.category).where(Category.name == category)
    if available_only:
        stmt = stmt.where(Book.available_quantity > 0)
    if query:
        pattern = f"%{query}%"
        stmt = stmt.where(
            or_(
                Book.title.ilike(pattern),
                Book.author.ilike(pattern),
                Book.genre.ilike(pattern),
                Book.publisher.ilike(pattern),
            )
        )
    books = list(db.scalars(stmt).unique().all())
    if query:
        books.sort(key=lambda item: search_score(item, query), reverse=True)

    db.add(ActivityLog(user_id=current_user.id, action="search_books", target_type="catalog", details={"query": query or "", "category": category or ""}))
    db.commit()

    suggestions = []
    if query:
        keywords = {tag for book in books[:4] for tag in book.tags}
        suggestions = sorted(keywords)[:6]
    return {
        "results": [book_to_dict(book, current_user.id) for book in books],
        "ai_suggestions": suggestions,
        "query": query or "",
        "total": len(books),
    }


@router.get("/featured")
def featured_books(db: Session = Depends(get_db)):
    books = list(
        db.scalars(
            select(Book)
            .options(joinedload(Book.category), joinedload(Book.notes), joinedload(Book.reviews).joinedload(Review.user), joinedload(Book.favorites), joinedload(Book.reservations))
            .order_by(Book.average_rating.desc(), Book.total_issues.desc())
            .limit(6)
        ).unique()
    )
    return {"items": [book_to_dict(book) for book in books]}


@router.get("/smart-search")
def smart_search(query: str = Query(min_length=1), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    books = list(
        db.scalars(
            select(Book).options(
                joinedload(Book.category),
                joinedload(Book.notes),
                joinedload(Book.reviews).joinedload(Review.user),
                joinedload(Book.favorites),
                joinedload(Book.reservations),
            )
        ).unique()
    )
    ranked = sorted(books, key=lambda item: search_score(item, query), reverse=True)
    top = ranked[:5]
    corrected_query = query.strip().lower()
    known_terms = {token.lower() for book in books for token in [book.title, book.author, book.genre, *(book.tags or [])]}
    if corrected_query not in known_terms:
        closest = max(known_terms, key=lambda term: SequenceMatcher(None, corrected_query, term).ratio(), default=corrected_query)
        if SequenceMatcher(None, corrected_query, closest).ratio() >= 0.6:
            corrected_query = closest
    category_suggestions = sorted({book.category.name for book in ranked[:5] if book.category})[:4]
    return {
        "query": query,
        "corrected_query": corrected_query,
        "matches": [book_to_dict(book, current_user.id) | {"semantic_score": search_score(book, query)} for book in top],
        "recommendations": [book.title for book in ranked[1:4]],
        "category_suggestions": category_suggestions,
        "explanation": f"Matched on title, author, tags, popularity, and fuzzy similarity for '{query}'.",
    }


@router.post("")
def create_book(
    payload: BookPayload,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(Role.admin, Role.librarian)),
):
    book = Book(**payload.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return {"id": book.id, "message": "Book added successfully"}


@router.put("/{book_id}")
def update_book(
    book_id: int,
    payload: BookPayload,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(Role.admin, Role.librarian)),
):
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    for field, value in payload.model_dump().items():
        setattr(book, field, value)
    db.commit()
    return {"message": "Book updated successfully"}


@router.delete("/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db), _: User = Depends(require_role(Role.admin, Role.librarian))):
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(book)
    db.commit()
    return {"message": "Book deleted successfully"}


@router.post("/{book_id}/favorite")
def toggle_favorite(book_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    favorite = db.scalar(select(FavoriteBook).where(FavoriteBook.book_id == book_id, FavoriteBook.user_id == current_user.id))
    if favorite:
        db.delete(favorite)
        db.commit()
        return {"message": "Removed from wishlist", "is_favorite": False}
    db.add(FavoriteBook(book_id=book_id, user_id=current_user.id))
    db.commit()
    return {"message": "Added to wishlist", "is_favorite": True}


@router.post("/{book_id}/reviews")
def add_review(book_id: int, payload: ReviewPayload, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    review = Review(book_id=book_id, user_id=current_user.id, rating=payload.rating, comment=payload.comment)
    db.add(review)
    db.flush()
    rating_data = db.execute(select(func.avg(Review.rating), func.count(Review.id)).where(Review.book_id == book_id)).one()
    book.average_rating = float(rating_data[0] or payload.rating)
    book.ratings_count = int(rating_data[1] or 1)
    db.commit()
    return {"message": "Review added", "rating": book.average_rating, "ratings_count": book.ratings_count}


@router.post("/{book_id}/stock-availability")
def toggle_stock_availability(
    book_id: int,
    payload: StockTogglePayload,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(Role.admin, Role.librarian)),
):
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    active_loans = sum(1 for loan in book.loans if loan.status.value in {"issued", "overdue"})
    if payload.available:
        book.available_quantity = max(book.quantity - active_loans, 0)
        status = "available"
    else:
        book.available_quantity = 0
        status = "not available"
    db.add(ActivityLog(user_id=current_user.id, action="toggle_stock", target_type="book", target_id=book.id, details={"status": status}))
    db.commit()
    return {"message": f"Book marked {status}", "available_quantity": book.available_quantity}
