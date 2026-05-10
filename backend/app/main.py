from __future__ import annotations

import json
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.api.router import api_router
from app.core.config import get_settings
from app.core.logging import configure_logging, logger
from app.core.security import hash_password
from app.db.models import (
    ActivityLog,
    Book,
    BookAsset,
    Category,
    FavoriteBook,
    Fine,
    IssuedBook,
    LoanStatus,
    Notification,
    Reservation,
    ReservationStatus,
    Review,
    Role,
    User,
)
from app.db.session import SessionLocal, create_db_and_tables

settings = get_settings()
BOOK_SEED_PATH = Path(__file__).resolve().parent / "data" / "books_seed.json"


def build_curated_school_books() -> list[dict]:
    curated_books = [
        {
            "title": "NCERT Physics Part 1 for Class 12",
            "subtitle": "Core science circulation title",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-PHY1",
            "publisher": "NCERT",
            "genre": "Science",
            "rack_number": "SCI-12A-01",
            "quantity": 14,
            "available_quantity": 14,
            "cover_image_url": "https://books.google.com/books/content?id=8L7hBwAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Class 12 physics textbook frequently issued during board preparation and practical revision.",
            "tags": ["ncert", "class 12", "physics", "school"],
            "average_rating": 4.8,
            "ratings_count": 412,
            "total_issues": 189,
            "ai_summary": "High-demand Class 12 NCERT physics text for theory, numericals, and board exam preparation.",
            "category_name": "Science",
            "publication_year": 2024,
            "pages": 288,
            "language": "en",
        },
        {
            "title": "NCERT Physics Part 2 for Class 12",
            "subtitle": "Electrostatics to modern physics",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-PHY2",
            "publisher": "NCERT",
            "genre": "Science",
            "rack_number": "SCI-12A-02",
            "quantity": 14,
            "available_quantity": 14,
            "cover_image_url": "https://books.google.com/books/content?id=8L7hBwAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Second Class 12 physics volume covering core board and entrance topics.",
            "tags": ["ncert", "class 12", "physics", "board"],
            "average_rating": 4.7,
            "ratings_count": 396,
            "total_issues": 174,
            "ai_summary": "Frequently issued second physics volume for Class 12 board, CUET, and revision support.",
            "category_name": "Science",
            "publication_year": 2024,
            "pages": 304,
            "language": "en",
        },
        {
            "title": "NCERT Chemistry Part 1 for Class 12",
            "subtitle": "Physical and organic units",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-CHE1",
            "publisher": "NCERT",
            "genre": "Science",
            "rack_number": "SCI-12B-01",
            "quantity": 12,
            "available_quantity": 12,
            "cover_image_url": "https://books.google.com/books/content?id=Q1-MEAAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Standard Class 12 chemistry textbook used for board exam preparation and issue circulation.",
            "tags": ["ncert", "class 12", "chemistry", "school"],
            "average_rating": 4.7,
            "ratings_count": 365,
            "total_issues": 168,
            "ai_summary": "Essential Class 12 chemistry volume with regular demand during practical and board exam season.",
            "category_name": "Science",
            "publication_year": 2024,
            "pages": 276,
            "language": "en",
        },
        {
            "title": "NCERT Chemistry Part 2 for Class 12",
            "subtitle": "Inorganic and applied chemistry",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-CHE2",
            "publisher": "NCERT",
            "genre": "Science",
            "rack_number": "SCI-12B-02",
            "quantity": 12,
            "available_quantity": 12,
            "cover_image_url": "https://books.google.com/books/content?id=Q1-MEAAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Second chemistry volume for Class 12, often issued together with Part 1.",
            "tags": ["ncert", "class 12", "chemistry", "board"],
            "average_rating": 4.7,
            "ratings_count": 342,
            "total_issues": 159,
            "ai_summary": "High-rotation chemistry companion title for Class 12 students preparing for boards and entrance tests.",
            "category_name": "Science",
            "publication_year": 2024,
            "pages": 264,
            "language": "en",
        },
        {
            "title": "NCERT Biology for Class 12",
            "subtitle": "Botany and zoology fundamentals",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-BIO",
            "publisher": "NCERT",
            "genre": "Science",
            "rack_number": "SCI-12C-01",
            "quantity": 15,
            "available_quantity": 15,
            "cover_image_url": "https://books.google.com/books/content?id=3OQVEAAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Board and NEET-oriented biology title with very high annual issue demand.",
            "tags": ["ncert", "class 12", "biology", "neet"],
            "average_rating": 4.9,
            "ratings_count": 488,
            "total_issues": 228,
            "ai_summary": "Core Class 12 biology textbook with consistently strong circulation among science students.",
            "category_name": "Science",
            "publication_year": 2024,
            "pages": 336,
            "language": "en",
        },
        {
            "title": "NCERT Mathematics Part 1 for Class 12",
            "subtitle": "Relations, calculus, matrices",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-MATH1",
            "publisher": "NCERT",
            "genre": "Mathematics",
            "rack_number": "MAT-12A-01",
            "quantity": 16,
            "available_quantity": 16,
            "cover_image_url": "https://books.google.com/books/content?id=KjWlzgEACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Class 12 mathematics volume commonly issued for calculus and algebra revision.",
            "tags": ["ncert", "class 12", "mathematics", "board"],
            "average_rating": 4.8,
            "ratings_count": 430,
            "total_issues": 214,
            "ai_summary": "High-demand first mathematics volume for board classes and regular reference use.",
            "category_name": "Mathematics",
            "publication_year": 2024,
            "pages": 256,
            "language": "en",
        },
        {
            "title": "NCERT Mathematics Part 2 for Class 12",
            "subtitle": "Integrals, vectors, probability",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-MATH2",
            "publisher": "NCERT",
            "genre": "Mathematics",
            "rack_number": "MAT-12A-02",
            "quantity": 16,
            "available_quantity": 16,
            "cover_image_url": "https://books.google.com/books/content?id=KjWlzgEACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Second mathematics volume for Class 12 with heavy use during exam season.",
            "tags": ["ncert", "class 12", "mathematics", "school"],
            "average_rating": 4.8,
            "ratings_count": 418,
            "total_issues": 205,
            "ai_summary": "Second Class 12 maths volume with steady circulation for homework, tests, and boards.",
            "category_name": "Mathematics",
            "publication_year": 2024,
            "pages": 248,
            "language": "en",
        },
        {
            "title": "NCERT English Flamingo for Class 12",
            "subtitle": "Core reader",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-FLAMINGO",
            "publisher": "NCERT",
            "genre": "Literature",
            "rack_number": "LIT-12A-01",
            "quantity": 10,
            "available_quantity": 10,
            "cover_image_url": "https://books.google.com/books/content?id=Y7x0EAAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Class 12 English core reader used for lessons, extracts, and exam preparation.",
            "tags": ["ncert", "class 12", "english", "literature"],
            "average_rating": 4.6,
            "ratings_count": 255,
            "total_issues": 121,
            "ai_summary": "Widely used English reader for regular issue and chapter reference in senior secondary sections.",
            "category_name": "Literature",
            "publication_year": 2024,
            "pages": 192,
            "language": "en",
        },
        {
            "title": "NCERT Vistas Supplementary Reader for Class 12",
            "subtitle": "Supplementary English text",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-VISTAS",
            "publisher": "NCERT",
            "genre": "Literature",
            "rack_number": "LIT-12A-02",
            "quantity": 10,
            "available_quantity": 10,
            "cover_image_url": "https://books.google.com/books/content?id=Y7x0EAAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Supplementary Class 12 English reader for prose and story issue demand.",
            "tags": ["ncert", "class 12", "english", "reader"],
            "average_rating": 4.5,
            "ratings_count": 219,
            "total_issues": 108,
            "ai_summary": "Supplementary literature volume for Class 12 English issue and classroom support.",
            "category_name": "Literature",
            "publication_year": 2024,
            "pages": 144,
            "language": "en",
        },
        {
            "title": "NCERT Accountancy Part 1 for Class 12",
            "subtitle": "Partnership and company accounts",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-ACC1",
            "publisher": "NCERT",
            "genre": "Commerce",
            "rack_number": "COM-12A-01",
            "quantity": 11,
            "available_quantity": 11,
            "cover_image_url": "https://books.google.com/books/content?id=5NhKzgEACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Senior secondary commerce title with regular demand before unit tests and board practice.",
            "tags": ["ncert", "class 12", "accountancy", "commerce"],
            "average_rating": 4.6,
            "ratings_count": 240,
            "total_issues": 126,
            "ai_summary": "First accountancy volume for Class 12 students with dependable circulation demand.",
            "category_name": "Commerce",
            "publication_year": 2024,
            "pages": 232,
            "language": "en",
        },
        {
            "title": "NCERT Accountancy Part 2 for Class 12",
            "subtitle": "Financial statements and analysis",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-ACC2",
            "publisher": "NCERT",
            "genre": "Commerce",
            "rack_number": "COM-12A-02",
            "quantity": 11,
            "available_quantity": 11,
            "cover_image_url": "https://books.google.com/books/content?id=5NhKzgEACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Second accountancy volume for Class 12 commerce circulation and revision use.",
            "tags": ["ncert", "class 12", "accountancy", "board"],
            "average_rating": 4.6,
            "ratings_count": 228,
            "total_issues": 117,
            "ai_summary": "Second Class 12 accountancy volume for practical and theory preparation.",
            "category_name": "Commerce",
            "publication_year": 2024,
            "pages": 224,
            "language": "en",
        },
        {
            "title": "NCERT Business Studies for Class 12",
            "subtitle": "Principles and functions of management",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-BST",
            "publisher": "NCERT",
            "genre": "Commerce",
            "rack_number": "COM-12B-01",
            "quantity": 10,
            "available_quantity": 10,
            "cover_image_url": "https://books.google.com/books/content?id=3ByPzgEACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Core Class 12 business studies text with consistent commerce issue demand.",
            "tags": ["ncert", "class 12", "business studies", "commerce"],
            "average_rating": 4.5,
            "ratings_count": 210,
            "total_issues": 109,
            "ai_summary": "Class 12 business studies textbook with high use during assignments and board exam preparation.",
            "category_name": "Commerce",
            "publication_year": 2024,
            "pages": 212,
            "language": "en",
        },
        {
            "title": "NCERT Economics Introductory Macroeconomics for Class 12",
            "subtitle": "Senior secondary economics core",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-ECO1",
            "publisher": "NCERT",
            "genre": "Economics",
            "rack_number": "ECO-12A-01",
            "quantity": 10,
            "available_quantity": 10,
            "cover_image_url": "https://books.google.com/books/content?id=R8fBzgEACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Macroeconomics textbook used in Class 12 commerce and humanities streams.",
            "tags": ["ncert", "class 12", "economics", "commerce"],
            "average_rating": 4.5,
            "ratings_count": 198,
            "total_issues": 103,
            "ai_summary": "Macroeconomics textbook for Class 12 with regular issue requests near exams.",
            "category_name": "Economics",
            "publication_year": 2024,
            "pages": 196,
            "language": "en",
        },
        {
            "title": "NCERT Indian Economic Development for Class 12",
            "subtitle": "Reference for economics and project work",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-ECO2",
            "publisher": "NCERT",
            "genre": "Economics",
            "rack_number": "ECO-12A-02",
            "quantity": 10,
            "available_quantity": 10,
            "cover_image_url": "https://books.google.com/books/content?id=R8fBzgEACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Commonly referenced economics title for project files and senior secondary assignments.",
            "tags": ["ncert", "class 12", "economics", "project"],
            "average_rating": 4.4,
            "ratings_count": 186,
            "total_issues": 97,
            "ai_summary": "Companion Class 12 economics title used for both theory and project support.",
            "category_name": "Economics",
            "publication_year": 2024,
            "pages": 204,
            "language": "en",
        },
        {
            "title": "NCERT History Themes in Indian History Part 1 for Class 12",
            "subtitle": "Ancient to medieval transitions",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-HIS1",
            "publisher": "NCERT",
            "genre": "History",
            "rack_number": "HIS-12A-01",
            "quantity": 9,
            "available_quantity": 9,
            "cover_image_url": "https://books.google.com/books/content?id=tOGxDwAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Humanities circulation title used for board study, notes, and long answers.",
            "tags": ["ncert", "class 12", "history", "humanities"],
            "average_rating": 4.5,
            "ratings_count": 173,
            "total_issues": 88,
            "ai_summary": "History volume for Class 12 with recurring issue requests in humanities sections.",
            "category_name": "History",
            "publication_year": 2024,
            "pages": 232,
            "language": "en",
        },
        {
            "title": "NCERT History Themes in Indian History Part 2 for Class 12",
            "subtitle": "Medieval and early modern themes",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-HIS2",
            "publisher": "NCERT",
            "genre": "History",
            "rack_number": "HIS-12A-02",
            "quantity": 9,
            "available_quantity": 9,
            "cover_image_url": "https://books.google.com/books/content?id=tOGxDwAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Second history volume with strong board-exam and assignment demand.",
            "tags": ["ncert", "class 12", "history", "board"],
            "average_rating": 4.5,
            "ratings_count": 167,
            "total_issues": 84,
            "ai_summary": "Second senior secondary history volume often paired with Part 1 for homework and revision.",
            "category_name": "History",
            "publication_year": 2024,
            "pages": 228,
            "language": "en",
        },
        {
            "title": "NCERT History Themes in Indian History Part 3 for Class 12",
            "subtitle": "Colonial and contemporary India",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-HIS3",
            "publisher": "NCERT",
            "genre": "History",
            "rack_number": "HIS-12A-03",
            "quantity": 9,
            "available_quantity": 9,
            "cover_image_url": "https://books.google.com/books/content?id=tOGxDwAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Third Class 12 history text for board preparation and map work support.",
            "tags": ["ncert", "class 12", "history", "maps"],
            "average_rating": 4.5,
            "ratings_count": 164,
            "total_issues": 82,
            "ai_summary": "Third Class 12 history volume supporting long-answer study and reference work.",
            "category_name": "History",
            "publication_year": 2024,
            "pages": 236,
            "language": "en",
        },
        {
            "title": "NCERT Geography Fundamentals of Human Geography for Class 12",
            "subtitle": "Human geography concepts",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-GEO1",
            "publisher": "NCERT",
            "genre": "Geography",
            "rack_number": "GEO-12A-01",
            "quantity": 8,
            "available_quantity": 8,
            "cover_image_url": "https://books.google.com/books/content?id=ni6JzgEACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Geography title often used for map-based preparation and project support.",
            "tags": ["ncert", "class 12", "geography", "humanities"],
            "average_rating": 4.4,
            "ratings_count": 149,
            "total_issues": 74,
            "ai_summary": "Class 12 human geography text for theory, diagrams, and map preparation.",
            "category_name": "Geography",
            "publication_year": 2024,
            "pages": 180,
            "language": "en",
        },
        {
            "title": "NCERT Geography India People and Economy for Class 12",
            "subtitle": "Economic and social geography",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-GEO2",
            "publisher": "NCERT",
            "genre": "Geography",
            "rack_number": "GEO-12A-02",
            "quantity": 8,
            "available_quantity": 8,
            "cover_image_url": "https://books.google.com/books/content?id=ni6JzgEACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Senior geography text supporting projects, maps, and board revision.",
            "tags": ["ncert", "class 12", "geography", "economy"],
            "average_rating": 4.4,
            "ratings_count": 144,
            "total_issues": 71,
            "ai_summary": "Regularly used Class 12 geography title with project and exam value.",
            "category_name": "Geography",
            "publication_year": 2024,
            "pages": 176,
            "language": "en",
        },
        {
            "title": "NCERT Political Science Contemporary World Politics for Class 12",
            "subtitle": "Political science reference",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-POL1",
            "publisher": "NCERT",
            "genre": "Political Science",
            "rack_number": "POL-12A-01",
            "quantity": 8,
            "available_quantity": 8,
            "cover_image_url": "https://books.google.com/books/content?id=OZ9aEAAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Political science text regularly used in humanities study and exam answer writing.",
            "tags": ["ncert", "class 12", "political science", "humanities"],
            "average_rating": 4.4,
            "ratings_count": 138,
            "total_issues": 68,
            "ai_summary": "Class 12 political science volume for contemporary themes and classroom reference.",
            "category_name": "Political Science",
            "publication_year": 2024,
            "pages": 172,
            "language": "en",
        },
        {
            "title": "NCERT Political Science Politics in India Since Independence for Class 12",
            "subtitle": "Indian politics and institutions",
            "author": "NCERT",
            "isbn": "SCH-NCERT12-POL2",
            "publisher": "NCERT",
            "genre": "Political Science",
            "rack_number": "POL-12A-02",
            "quantity": 8,
            "available_quantity": 8,
            "cover_image_url": "https://books.google.com/books/content?id=OZ9aEAAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Second political science title for Class 12 with strong board and project demand.",
            "tags": ["ncert", "class 12", "political science", "india"],
            "average_rating": 4.4,
            "ratings_count": 131,
            "total_issues": 65,
            "ai_summary": "Political science title supporting answer writing and chapter reference for senior secondary students.",
            "category_name": "Political Science",
            "publication_year": 2024,
            "pages": 184,
            "language": "en",
        },
        {
            "title": "Oxford School Atlas",
            "subtitle": "Standard map reference for classrooms and library counter issue",
            "author": "Oxford University Press",
            "isbn": "SCH-OXFORD-ATLAS",
            "publisher": "Oxford University Press",
            "genre": "Reference",
            "rack_number": "REF-MAP-01",
            "quantity": 9,
            "available_quantity": 9,
            "cover_image_url": "https://books.google.com/books/content?id=muDDAAAACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Popular atlas reference requested for geography work, competitive exams, and map practice.",
            "tags": ["atlas", "maps", "reference", "school"],
            "average_rating": 4.7,
            "ratings_count": 301,
            "total_issues": 133,
            "ai_summary": "Common library atlas for map work, school assignments, and reference desk use.",
            "category_name": "Reference",
            "publication_year": 2023,
            "pages": 96,
            "language": "en",
        },
        {
            "title": "Oxford Student English-Hindi Dictionary",
            "subtitle": "Reference desk copy",
            "author": "Oxford University Press",
            "isbn": "SCH-OXFORD-DICT",
            "publisher": "Oxford University Press",
            "genre": "Reference",
            "rack_number": "REF-LAN-01",
            "quantity": 6,
            "available_quantity": 6,
            "cover_image_url": "https://books.google.com/books/content?id=Aqz2DwAAQBAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Useful bilingual reference title for everyday language support in Indian school libraries.",
            "tags": ["dictionary", "reference", "english", "hindi"],
            "average_rating": 4.6,
            "ratings_count": 204,
            "total_issues": 92,
            "ai_summary": "Reliable English-Hindi dictionary for school reference and student support.",
            "category_name": "Reference",
            "publication_year": 2022,
            "pages": 784,
            "language": "en",
        },
        {
            "title": "Wren and Martin High School English Grammar and Composition",
            "subtitle": "Grammar support title",
            "author": "P. C. Wren and H. Martin",
            "isbn": "SCH-WREN-MARTIN",
            "publisher": "S. Chand",
            "genre": "Language",
            "rack_number": "LAN-GRM-01",
            "quantity": 12,
            "available_quantity": 12,
            "cover_image_url": "https://books.google.com/books/content?id=3cE0zwEACAAJ&printsec=frontcover&img=1&zoom=1&source=gbs_api",
            "description": "Very common Indian school library grammar title for correction work and exam preparation.",
            "tags": ["grammar", "english", "school", "reference"],
            "average_rating": 4.8,
            "ratings_count": 520,
            "total_issues": 244,
            "ai_summary": "A classic grammar support book frequently issued in Indian school libraries.",
            "category_name": "Language",
            "publication_year": 2023,
            "pages": 688,
            "language": "en",
        },
    ]
    return curated_books


def merge_school_catalog(seed_books: list[dict]) -> list[dict]:
    merged = list(seed_books)
    existing_isbns = {item.get("isbn") for item in seed_books}
    for item in build_curated_school_books():
        if item["isbn"] not in existing_isbns:
            merged.append(item)
    return merged


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    create_db_and_tables()
    seed_platform_data()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_v1_prefix)


def seed_platform_data() -> None:
    db = SessionLocal()
    try:
        user_specs = [
            {
                "email": "admin@aetherlibrary.com",
                "password": "Admin@123",
                "full_name": "Aarav Dean",
                "role": Role.admin,
                "department": "Administration",
            },
            {
                "email": "librarian@aetherlibrary.com",
                "password": "Library@123",
                "full_name": "Meera Sharma",
                "role": Role.librarian,
                "department": "Library Operations",
            },
            {
                "email": "student@aetherlibrary.com",
                "password": "Student@123",
                "full_name": "Riya Patel",
                "role": Role.student,
                "department": "Computer Science",
                "student_id": "STU-24017",
                "phone": "9876543210",
            },
            {
                "email": "ananya.sharma@student.local",
                "password": "Student@123",
                "full_name": "Ananya Sharma",
                "role": Role.student,
                "department": "Class 8",
                "student_id": "CLS8-24018",
                "phone": "9876543211",
            },
            {
                "email": "rahul.verma@student.local",
                "password": "Student@123",
                "full_name": "Rahul Verma",
                "role": Role.student,
                "department": "Class 9",
                "student_id": "CLS9-24019",
                "phone": "9876543212",
            },
            {
                "email": "sana.khan@student.local",
                "password": "Student@123",
                "full_name": "Sana Khan",
                "role": Role.student,
                "department": "Class 10",
                "student_id": "CLS10-24020",
                "phone": "9876543213",
            },
            {
                "email": "mohit.singh@student.local",
                "password": "Student@123",
                "full_name": "Mohit Singh",
                "role": Role.student,
                "department": "Class 11",
                "student_id": "CLS11-24021",
                "phone": "9876543214",
            },
        ]
        users: list[User] = []
        created_anything = False
        for spec in user_specs:
            existing_user = db.scalar(select(User).where(User.email == spec["email"]))
            if existing_user:
                existing_user.hashed_password = hash_password(spec["password"])
                existing_user.full_name = spec["full_name"]
                existing_user.role = spec["role"]
                existing_user.department = spec["department"]
                existing_user.student_id = spec.get("student_id")
                existing_user.phone = spec.get("phone")
                existing_user.is_active = True
                users.append(existing_user)
                created_anything = True
                continue
            user = User(
                email=spec["email"],
                hashed_password=hash_password(spec["password"]),
                full_name=spec["full_name"],
                role=spec["role"],
                department=spec["department"],
                student_id=spec.get("student_id"),
            )
            db.add(user)
            db.flush()
            users.append(user)
            created_anything = True

        if BOOK_SEED_PATH.exists():
            seed_books = json.loads(BOOK_SEED_PATH.read_text(encoding="utf-8"))
        else:
            seed_books = []
        seed_books = merge_school_catalog(seed_books)

        category_specs = []
        for name in sorted({item.get("category_name", "General") for item in seed_books} or {"General"}):
            category_specs.append({"name": name, "icon": "BookOpen", "description": f"{name} books for active school and library circulation."})
        categories: list[Category] = []
        category_by_name: dict[str, Category] = {}
        for spec in category_specs:
            existing_category = db.scalar(select(Category).where(Category.name == spec["name"]))
            if existing_category:
                categories.append(existing_category)
                category_by_name[existing_category.name] = existing_category
                continue
            category = Category(**spec)
            db.add(category)
            db.flush()
            categories.append(category)
            category_by_name[category.name] = category
            created_anything = True

        book_specs = seed_books
        books: list[Book] = []
        book_by_isbn: dict[str, Book] = {}
        for spec in book_specs:
            existing_book = db.scalar(select(Book).where(Book.isbn == spec["isbn"]))
            if existing_book:
                category_name = spec["category_name"]
                existing_book.title = spec["title"]
                existing_book.subtitle = spec.get("subtitle")
                existing_book.author = spec["author"]
                existing_book.publisher = spec["publisher"]
                existing_book.genre = spec["genre"]
                existing_book.rack_number = spec["rack_number"]
                existing_book.quantity = spec["quantity"]
                existing_book.available_quantity = min(spec["available_quantity"], spec["quantity"])
                existing_book.cover_image_url = spec["cover_image_url"]
                existing_book.description = spec["description"]
                existing_book.tags = spec["tags"]
                existing_book.average_rating = spec["average_rating"]
                existing_book.ratings_count = spec["ratings_count"]
                existing_book.total_issues = max(existing_book.total_issues, spec["total_issues"])
                existing_book.ai_summary = spec["ai_summary"]
                existing_book.language = spec["language"]
                existing_book.publication_year = spec["publication_year"]
                existing_book.pages = spec["pages"]
                existing_book.category_id = category_by_name[category_name].id
                books.append(existing_book)
                book_by_isbn[existing_book.isbn] = existing_book
                created_anything = True
                continue
            payload = dict(spec)
            category_name = payload.pop("category_name")
            payload["category_id"] = category_by_name[category_name].id
            book = Book(**payload)
            db.add(book)
            db.flush()
            books.append(book)
            book_by_isbn[book.isbn] = book
            created_anything = True

        asset_specs = []
        for isbn, book in list(book_by_isbn.items())[:18]:
            asset_specs.append((book.id, f"{book.title[:30]} Notes", "pdf", f"https://example.com/assets/{book.id}-notes.pdf"))
        for book_id, asset_name, asset_type, asset_url in asset_specs:
            existing_asset = db.scalar(select(BookAsset).where(BookAsset.book_id == book_id, BookAsset.asset_name == asset_name))
            if not existing_asset:
                db.add(BookAsset(book_id=book_id, asset_name=asset_name, asset_type=asset_type, asset_url=asset_url))
                created_anything = True

        student_user = next(user for user in users if user.role == Role.student)
        librarian_user = next(user for user in users if user.role == Role.librarian)

        loan_target_books = list(book_by_isbn.values())[:6]
        loan_specs = [
            {
                "book_id": loan_target_books[0].id,
                "student_id": student_user.id,
                "librarian_id": librarian_user.id,
                "issue_date": date.today() - timedelta(days=3),
                "due_date": date.today() + timedelta(days=4),
                "status": LoanStatus.issued,
                "request_note": "Issued from librarian panel.",
            },
            {
                "book_id": loan_target_books[1].id,
                "student_id": student_user.id,
                "librarian_id": librarian_user.id,
                "issue_date": date.today() - timedelta(days=12),
                "due_date": date.today() - timedelta(days=5),
                "status": LoanStatus.overdue,
                "request_note": "Late return pending.",
            },
        ]
        issued: list[IssuedBook] = []
        for spec in loan_specs:
            existing_loan = db.scalar(
                select(IssuedBook).where(
                    IssuedBook.book_id == spec["book_id"],
                    IssuedBook.student_id == spec["student_id"],
                    IssuedBook.request_note == spec["request_note"],
                )
            )
            if existing_loan:
                issued.append(existing_loan)
                continue
            loan = IssuedBook(**spec)
            db.add(loan)
            db.flush()
            issued.append(loan)
            created_anything = True

        overdue_loan = next((loan for loan in issued if loan.status == LoanStatus.overdue), None)
        if overdue_loan:
            existing_fine = db.scalar(select(Fine).where(Fine.loan_id == overdue_loan.id))
            if not existing_fine:
                db.add(Fine(loan_id=overdue_loan.id, amount=16.0, paid_amount=0.0, reason="Overdue by 2 days", status="pending"))
                created_anything = True

        reservation = db.scalar(select(Reservation).where(Reservation.book_id == loan_target_books[2].id, Reservation.student_id == student_user.id))
        if not reservation:
            db.add(
                Reservation(
                    book_id=loan_target_books[2].id,
                    student_id=student_user.id,
                    queue_position=1,
                    status=ReservationStatus.approved,
                )
            )
            created_anything = True

        favorite_specs = [(book.id, student_user.id) for book in loan_target_books[3:5]]
        for book_id, user_id in favorite_specs:
            favorite = db.scalar(select(FavoriteBook).where(FavoriteBook.book_id == book_id, FavoriteBook.user_id == user_id))
            if not favorite:
                db.add(FavoriteBook(book_id=book_id, user_id=user_id))
                created_anything = True

        review_specs = [
            (loan_target_books[0].id, student_user.id, 5, "Useful title for regular school library reference and issue."),
            (loan_target_books[1].id, librarian_user.id, 4, "Good circulation title and commonly demanded by students."),
        ]
        for book_id, user_id, rating, comment in review_specs:
            review = db.scalar(select(Review).where(Review.book_id == book_id, Review.user_id == user_id))
            if not review:
                db.add(Review(book_id=book_id, user_id=user_id, rating=rating, comment=comment))
                created_anything = True

        notification_specs = [
            (
                student_user.id,
                "Due date reminder",
                f"{loan_target_books[0].title} is due in 4 days. Return or renew from the circulation desk.",
            ),
            (
                student_user.id,
                "Overdue alert",
                f"{loan_target_books[1].title} is overdue. Current fine is increasing by Rs 20 per day.",
            ),
            (
                librarian_user.id,
                "Reservation ready",
                "A reserved copy is ready for student pickup at the circulation desk.",
            ),
        ]
        for user_id, title, message in notification_specs:
            notification = db.scalar(select(Notification).where(Notification.user_id == user_id, Notification.title == title))
            if not notification:
                db.add(Notification(user_id=user_id, title=title, message=message))
                created_anything = True

        admin_user = next(user for user in users if user.role == Role.admin)
        activity_specs = [
            (admin_user.id, "seed_admin", "system", None, {"note": "Platform bootstrap complete"}),
            (librarian_user.id, "issue_book", "loan", issued[0].id if issued else None, {"student": student_user.full_name}),
            (student_user.id, "search_books", "catalog", None, {"query": "python"}),
        ]
        for user_id, action, target_type, target_id, details in activity_specs:
            existing_log = db.scalar(select(ActivityLog).where(ActivityLog.user_id == user_id, ActivityLog.action == action))
            if not existing_log:
                db.add(ActivityLog(user_id=user_id, action=action, target_type=target_type, target_id=target_id, details=details))
                created_anything = True

        db.commit()
        if created_anything:
            logger.warning("Ensured demo library users exist: admin@aetherlibrary.com, librarian@aetherlibrary.com, student@aetherlibrary.com")
    finally:
        db.close()
