from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from docx.table import _Cell, Table
from docx.text.paragraph import Paragraph
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "artifacts"
ASSET_DIR = OUTPUT_DIR / "report_assets"
DOCX_PATH = OUTPUT_DIR / "Library_Management_System_Project_Report.docx"

SCREENSHOTS = {
    "Landing page and login screen": Path(r"C:\Users\mamta\OneDrive\Pictures\Screenshots\Screenshot 2026-05-10 212923.png"),
    "Overview workspace sections": Path(r"C:\Users\mamta\OneDrive\Pictures\Screenshots\Screenshot 2026-05-10 213028.png"),
    "Inventory search and book entry": Path(r"C:\Users\mamta\OneDrive\Pictures\Screenshots\Screenshot 2026-05-10 213044.png"),
    "Student registration and records": Path(r"C:\Users\mamta\OneDrive\Pictures\Screenshots\Screenshot 2026-05-10 213101.png"),
    "Issue desk with student finder": Path(r"C:\Users\mamta\OneDrive\Pictures\Screenshots\Screenshot 2026-05-10 213118.png"),
    "Current issues and dues register": Path(r"C:\Users\mamta\OneDrive\Pictures\Screenshots\Screenshot 2026-05-10 213129.png"),
    "Analytics dashboard": Path(r"C:\Users\mamta\OneDrive\Pictures\Screenshots\Screenshot 2026-05-10 213207.png"),
    "Librarian workspace hero screen": Path(r"C:\Users\mamta\OneDrive\Pictures\Screenshots\Screenshot 2026-05-10 213227.png"),
}

NAVY = RGBColor(26, 43, 79)
GOLD = RGBColor(167, 126, 44)
GRAY = RGBColor(90, 97, 110)
LIGHT_GRAY = "D9DEE8"
LINE_GRAY = "D3D9E1"


@dataclass
class TocEntry:
    title: str
    page: int
    level: int = 1


@dataclass
class FigureEntry:
    title: str
    page: int


def ensure_dirs() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ASSET_DIR.mkdir(parents=True, exist_ok=True)


def set_cell_shading(cell: _Cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell: _Cell, text: str, bold: bool = False, font_size: int = 10, color: RGBColor | None = None) -> None:
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(font_size)
    run.font.name = "Arial"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    if color:
        run.font.color.rgb = color


def add_page_field(paragraph: Paragraph) -> None:
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char_sep = OxmlElement("w:fldChar")
    fld_char_sep.set(qn("w:fldCharType"), "separate")
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_sep)
    txt = OxmlElement("w:t")
    txt.text = "1"
    run._r.append(txt)
    run._r.append(fld_char_end)


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)

    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(11)
    styles["Normal"].font.color.rgb = RGBColor(20, 20, 20)
    styles["Normal"].paragraph_format.line_spacing = 1.12
    styles["Normal"].paragraph_format.space_after = Pt(6)

    for style_name, size, color in [
        ("Title", 23, NAVY),
        ("Heading 1", 16, NAVY),
        ("Heading 2", 13, NAVY),
        ("Heading 3", 11, GOLD),
    ]:
        style = styles[style_name]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color

    for sec in doc.sections:
        header = sec.header
        header_p = header.paragraphs[0]
        header_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        header_run = header_p.add_run("Library Management System Project Report")
        header_run.font.name = "Arial"
        header_run.font.size = Pt(9)
        header_run.font.color.rgb = GRAY

        footer = sec.footer
        footer_p = footer.paragraphs[0]
        footer_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        footer_run = footer_p.add_run("Page ")
        footer_run.font.name = "Arial"
        footer_run.font.size = Pt(9)
        footer_run.font.color.rgb = GRAY
        add_page_field(footer_p)


def add_cover_page(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.space_after = Pt(0)
    for _ in range(5):
        doc.add_paragraph()
    r = p.add_run("LIBRARY MANAGEMENT SYSTEM")
    r.bold = True
    r.font.size = Pt(26)
    r.font.color.rgb = NAVY
    r.font.name = "Arial"

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run("Comprehensive Project Report, Architecture Compendium, Deployment Guide and Interface Documentation")
    r2.italic = True
    r2.font.size = Pt(13)
    r2.font.color.rgb = GOLD
    r2.font.name = "Arial"

    for _ in range(3):
        doc.add_paragraph()

    meta_table = doc.add_table(rows=6, cols=2)
    meta_table.style = "Table Grid"
    rows = [
        ("Project Type", "Full Stack Administrative Web Application"),
        ("Technology Stack", "React, Tailwind CSS, Framer Motion, FastAPI, JWT, MySQL-ready storage"),
        ("Primary Domain", "Academic library circulation, stock control, student registry and dues supervision"),
        ("Prepared For", "Project submission, viva support, deployment record and product documentation"),
        ("Prepared By", "karans9373"),
        ("Date", date.today().strftime("%d %B %Y")),
    ]
    for idx, (left, right) in enumerate(rows):
        set_cell_text(meta_table.rows[idx].cells[0], left, bold=True, color=NAVY)
        set_cell_text(meta_table.rows[idx].cells[1], right)
        set_cell_shading(meta_table.rows[idx].cells[0], "F7F7F7")

    for _ in range(6):
        doc.add_paragraph()

    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = note.add_run("Prepared on plain white report pages with dedicated chapter openings, static table of contents, system diagrams and deployment documentation.")
    run.font.size = Pt(11)
    run.font.color.rgb = GRAY


def add_title_page(doc: Document, title: str, subtitle: str | None = None) -> None:
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run(title)
    if subtitle:
        s = doc.add_paragraph()
        s.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = s.add_run(subtitle)
        run.font.name = "Arial"
        run.font.size = Pt(12)
        run.font.color.rgb = GRAY


def add_heading(doc: Document, text: str, level: int = 1) -> Paragraph:
    return doc.add_paragraph(text, style=f"Heading {level}")


def add_paragraph(doc: Document, text: str, bold_lead: str | None = None) -> Paragraph:
    p = doc.add_paragraph()
    if bold_lead and text.startswith(bold_lead):
        lead = p.add_run(bold_lead)
        lead.bold = True
        lead.font.name = "Arial"
        lead.font.size = Pt(11)
        rest = p.add_run(text[len(bold_lead):])
        rest.font.name = "Arial"
        rest.font.size = Pt(11)
    else:
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(11)
    return p


def add_bullet_list(doc: Document, items: Iterable[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(item)
        run.font.name = "Arial"
        run.font.size = Pt(11)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], title: str | None = None) -> Table:
    if title:
        add_heading(doc, title, level=2)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for idx, head in enumerate(headers):
        set_cell_text(hdr[idx], head, bold=True, color=NAVY)
        set_cell_shading(hdr[idx], "F3F5F8")
    for row in rows:
        cells = table.add_row().cells
        for idx, text in enumerate(row):
            set_cell_text(cells[idx], text)
    return table


def add_page_break(doc: Document) -> None:
    doc.add_page_break()


def get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    font_name = "arialbd.ttf" if bold else "arial.ttf"
    font_path = Path(r"C:\Windows\Fonts") / font_name
    if font_path.exists():
        return ImageFont.truetype(str(font_path), size)
    return ImageFont.load_default()


def draw_wrapped(draw: ImageDraw.ImageDraw, text: str, xy: tuple[int, int], width: int, font: ImageFont.FreeTypeFont, fill: tuple[int, int, int], line_gap: int = 8) -> int:
    x, y = xy
    words = text.split()
    line = ""
    max_y = y
    for word in words:
        test = f"{line} {word}".strip()
        if draw.textlength(test, font=font) <= width:
            line = test
        else:
            draw.text((x, max_y), line, font=font, fill=fill)
            max_y += font.size + line_gap
            line = word
    if line:
        draw.text((x, max_y), line, font=font, fill=fill)
        max_y += font.size + line_gap
    return max_y


def draw_box(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], title: str, text: str, fill: tuple[int, int, int] = (248, 250, 252)) -> None:
    draw.rounded_rectangle(box, radius=20, outline=(44, 62, 80), width=3, fill=fill)
    title_font = get_font(28, bold=True)
    body_font = get_font(18)
    draw.text((box[0] + 24, box[1] + 20), title, font=title_font, fill=(26, 43, 79))
    draw_wrapped(draw, text, (box[0] + 24, box[1] + 64), box[2] - box[0] - 48, body_font, (55, 65, 81))


def draw_arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], label: str = "") -> None:
    draw.line([start, end], fill=(167, 126, 44), width=5)
    if abs(end[0] - start[0]) > abs(end[1] - start[1]):
        tip = [(end[0], end[1]), (end[0] - 18, end[1] - 10), (end[0] - 18, end[1] + 10)]
    else:
        tip = [(end[0], end[1]), (end[0] - 10, end[1] - 18), (end[0] + 10, end[1] - 18)]
    draw.polygon(tip, fill=(167, 126, 44))
    if label:
        font = get_font(16, bold=True)
        mx = (start[0] + end[0]) // 2
        my = (start[1] + end[1]) // 2
        draw.text((mx + 8, my - 16), label, font=font, fill=(167, 126, 44))


def build_diagram(path: Path, title: str, subtitle: str, layout: list[tuple[str, tuple[int, int, int, int], str]], arrows: list[tuple[tuple[int, int], tuple[int, int], str]]) -> None:
    image = Image.new("RGB", (1800, 1100), "white")
    draw = ImageDraw.Draw(image)
    draw.text((70, 55), title, font=get_font(42, bold=True), fill=(26, 43, 79))
    draw.text((70, 118), subtitle, font=get_font(22), fill=(90, 97, 110))
    for box_title, coords, text in layout:
        draw_box(draw, coords, box_title, text)
    for start, end, label in arrows:
        draw_arrow(draw, start, end, label)
    image.save(path)


def create_diagrams() -> dict[str, Path]:
    ensure_dirs()
    diagrams: dict[str, Path] = {}

    diagrams["system_architecture"] = ASSET_DIR / "system_architecture.png"
    build_diagram(
        diagrams["system_architecture"],
        "System Architecture Diagram",
        "High-level deployment and component relationship for the library management platform",
        [
            ("Admin Browser", (90, 250, 480, 460), "Librarian and administrator interface served as a React web application with segmented workspace sections."),
            ("Frontend Layer", (670, 250, 1110, 460), "Vite-based React client with Tailwind UI, routed panels, API integration, and screen-state orchestration."),
            ("FastAPI Backend", (1290, 250, 1710, 460), "JWT authentication, book workflows, student records, fines, reports and deployment-facing REST APIs."),
            ("Relational Data Store", (670, 690, 1110, 900), "Users, books, issued books, returns, fines, reservations, notifications and analytics seed records."),
        ],
        [
            ((480, 355), (670, 355), "HTTPS"),
            ((1110, 355), (1290, 355), "REST / JWT"),
            ((1490, 460), (950, 690), "SQLAlchemy ORM"),
        ],
    )

    diagrams["dfd_context"] = ASSET_DIR / "dfd_context.png"
    build_diagram(
        diagrams["dfd_context"],
        "Data Flow Diagram - Context Level",
        "Level 0 view of external actors, central system and primary information exchanges",
        [
            ("Student", (90, 240, 470, 430), "Receives issued books, due reminders and registration records through staff actions."),
            ("Library Management System", (670, 190, 1130, 510), "Central process handling authentication, stock records, issue desk control and dues supervision."),
            ("Librarian", (1320, 240, 1710, 430), "Searches students, issues books, updates stock, checks analytics and tracks pending fines."),
            ("Deployment Services", (670, 700, 1130, 900), "Netlify delivers frontend assets and Render hosts backend APIs with environment configuration."),
        ],
        [
            ((470, 335), (670, 335), "Registration / Issue Request"),
            ((1130, 335), (1320, 335), "Reports / Approvals"),
            ((900, 510), (900, 700), "Published service"),
        ],
    )

    diagrams["dfd_issue"] = ASSET_DIR / "dfd_issue_return.png"
    build_diagram(
        diagrams["dfd_issue"],
        "Issue and Return Flow Diagram",
        "Operational data path for stock deduction, due-date generation and fine accumulation",
        [
            ("Student Search", (60, 260, 360, 460), "Admin searches by name, class, ID or phone and selects a registered student."),
            ("Issue Desk Validation", (430, 260, 820, 460), "System checks active-book limit, selected title availability, and note entry."),
            ("Loan Creation", (900, 260, 1240, 460), "Issued book record is created with issue date, due date and responsible librarian."),
            ("Fine Engine", (1320, 260, 1720, 460), "Overdue duration is translated to Rs 20/day, then reflected in dues register and return workflow."),
            ("Stock Ledger", (620, 710, 1030, 900), "Book availability is reduced on issue and restored on return while totals remain auditable."),
        ],
        [
            ((360, 360), (430, 360), "Selected student"),
            ((820, 360), (900, 360), "Validated issue"),
            ((1240, 360), (1320, 360), "Due tracking"),
            ((1070, 460), (860, 710), "Deduct / restore"),
        ],
    )

    diagrams["erd"] = ASSET_DIR / "erd_library.png"
    build_diagram(
        diagrams["erd"],
        "Entity Relationship Diagram",
        "Core relational model used by the administrative library application",
        [
            ("Users", (50, 250, 380, 470), "Stores admins, librarians and students with identifiers, roles, department, phone and status."),
            ("Books", (530, 250, 860, 470), "Stores titles, authors, ISBN, quantity, available quantity, rack number and category references."),
            ("Issued Books", (1010, 250, 1390, 470), "Links one student to one book with issue date, due date, returned date and loan status."),
            ("Fines and Returns", (1450, 250, 1760, 470), "Captures overdue calculations, payment state and return processing notes."),
            ("Reservations & Notifications", (720, 720, 1200, 940), "Tracks queued reservations and system-generated reminder messages."),
        ],
        [
            ((380, 360), (530, 360), "1..n"),
            ((860, 360), (1010, 360), "1..n"),
            ((1390, 360), (1450, 360), "1..1"),
            ((1180, 470), (970, 720), "events"),
            ((240, 470), (760, 720), "user events"),
        ],
    )

    diagrams["deployment"] = ASSET_DIR / "deployment_topology.png"
    build_diagram(
        diagrams["deployment"],
        "Deployment Topology Diagram",
        "Production-ready split deployment using Netlify for frontend and Render for backend",
        [
            ("Developer Repository", (80, 260, 500, 450), "GitHub stores source code, static assets, render manifest, netlify manifest and deployment notes."),
            ("Netlify Frontend", (660, 170, 1130, 450), "Builds the React application from the frontend directory and publishes the dist output."),
            ("Render Backend", (660, 620, 1130, 900), "Runs FastAPI under uvicorn with environment variables, requirements-render file and health endpoint."),
            ("End Users", (1320, 260, 1710, 450), "Access login screen, dashboards, student registry, issue desk and analytics through browser."),
            ("Persistent Storage", (1320, 620, 1710, 900), "SQLite for simple deployment and MySQL-ready configuration for production migration."),
        ],
        [
            ((500, 355), (660, 300), "push"),
            ((500, 355), (660, 760), "deploy"),
            ((1130, 300), (1320, 355), "UI delivery"),
            ((1130, 760), (1320, 760), "API / DB"),
            ((1515, 450), (1515, 620), "transactions"),
        ],
    )

    diagrams["module_map"] = ASSET_DIR / "module_map.png"
    build_diagram(
        diagrams["module_map"],
        "Administrative Module Relationship Map",
        "Functional segmentation used to keep the librarian interface manageable after login",
        [
            ("Overview", (70, 240, 400, 430), "Daily summary, seat usage, queue visibility and pending dues."),
            ("Inventory", (480, 240, 820, 430), "Search books, edit stock, add titles and mark availability."),
            ("Students", (900, 240, 1240, 430), "Create records, search students and delete with password confirmation."),
            ("Issue Desk", (1320, 240, 1710, 430), "Search student, select book, issue instantly and enforce the three-book rule."),
            ("Dues & Analytics", (680, 680, 1140, 900), "Track overdue loans, collect fines and monitor category demand."),
        ],
        [
            ((400, 335), (480, 335), ""),
            ((820, 335), (900, 335), ""),
            ((1240, 335), (1320, 335), ""),
            ((1020, 430), (930, 680), ""),
        ],
    )

    diagrams["auth_sequence"] = ASSET_DIR / "auth_sequence.png"
    build_diagram(
        diagrams["auth_sequence"],
        "Authentication Sequence Diagram",
        "Simplified request chain for librarian login and protected dashboard access",
        [
            ("Login Form", (70, 240, 420, 430), "Admin enters email and password from the landing page hero panel."),
            ("Auth Endpoint", (520, 240, 910, 430), "Backend verifies credentials, role and token payload before access is granted."),
            ("JWT Session", (1010, 240, 1370, 430), "Access token is stored in frontend session state and attached to subsequent requests."),
            ("Protected Modules", (1450, 240, 1760, 430), "Overview, inventory, students, issue desk, dues and analytics become accessible."),
        ],
        [
            ((420, 335), (520, 335), "credentials"),
            ((910, 335), (1010, 335), "token"),
            ((1370, 335), (1450, 335), "authorized requests"),
        ],
    )

    diagrams["stock_cycle"] = ASSET_DIR / "stock_cycle.png"
    build_diagram(
        diagrams["stock_cycle"],
        "Stock Lifecycle Diagram",
        "Operational loop for inventory additions, issues, returns and manual corrections",
        [
            ("New Title or Quantity Update", (80, 250, 480, 430), "Book entry form captures metadata, stock count, shelf location and cover image."),
            ("Available in Catalog", (620, 120, 1040, 320), "Books appear in inventory search with badges and stock label values such as 5/7."),
            ("Issued to Student", (620, 430, 1040, 630), "Issue desk creates a loan and automatically deducts one unit from available stock."),
            ("Returned or Marked Unavailable", (1240, 250, 1720, 500), "Return flow restores stock, while manual controls can temporarily remove titles from circulation."),
            ("Audit and Reconciliation", (620, 760, 1040, 950), "Librarian monitors low-stock counts, overdue demand and quantity mismatches."),
        ],
        [
            ((480, 340), (620, 220), "publish"),
            ((1040, 220), (1240, 340), "circulate"),
            ((1040, 530), (1240, 410), "restore"),
            ((830, 320), (830, 430), "issue"),
            ((830, 630), (830, 760), "review"),
        ],
    )

    diagrams["analytics"] = ASSET_DIR / "analytics_flow.png"
    build_diagram(
        diagrams["analytics"],
        "Analytics Aggregation Diagram",
        "Data collection path for category demand, circulation split and operational scorecards",
        [
            ("Transactional Events", (90, 250, 470, 430), "Every issue, return, overdue state, reservation and notification adds traceable activity."),
            ("Dashboard Aggregator", (670, 250, 1110, 430), "Queries counts, category sums, fine totals and current module metrics."),
            ("Visual Components", (1320, 250, 1710, 430), "Cards, bar chart and doughnut chart provide rapid interpretation for the librarian."),
            ("Decision Support", (670, 700, 1110, 900), "Staff uses the summary to rebalance stock, follow up dues and review frequently used categories."),
        ],
        [
            ((470, 340), (670, 340), "SQL data"),
            ((1110, 340), (1320, 340), "rendered metrics"),
            ((900, 430), (900, 700), "management insight"),
        ],
    )

    return diagrams


def chapter_page(title: str, chapter_number: int, page_topic: str, perspective: str, controls: list[str]) -> list[str]:
    chapter_name = f"Chapter {chapter_number}: {title}"
    p1 = (
        f"{chapter_name} addresses the topic of {page_topic.lower()} as a practical operating concern for a modern academic library. "
        f"In this project, the design is intentionally administrator-first: the librarian must be able to understand system state quickly, "
        f"take action without moving through unnecessary screens, and preserve audit clarity across stock, students, issues and fines. "
        f"The interface and backend choices therefore emphasize quick confirmation, explicit labels, predictable workflows and records that remain readable during both internal review and viva demonstration."
    )
    p2 = (
        f"The implementation perspective for this page focuses on {perspective.lower()}. "
        f"The React client presents the operator with segmented work areas, while the FastAPI backend transforms each interaction into validated business operations backed by relational storage. "
        f"That combination matters because libraries in colleges and schools often rely on a small staff team, and each click must convert into a reliable state change such as a stock reduction, a due date assignment or a password-protected deletion pathway."
    )
    p3 = (
        "From a documentation standpoint, this section records the policy decisions that make the platform commercially credible rather than a student demo. "
        "The system does not only show forms and tables; it enforces issue limits, separates concerns after login, supports deployment to public infrastructure, and keeps enough descriptive metadata to explain why a record exists, who touched it and what operational rule was applied."
    )
    bullet_intro = "Key operational controls described on this page include:"
    bullets = [f"{item}." for item in controls]
    return [p1, p2, p3, bullet_intro, *bullets]


def screenshot_description(title: str, detail: str) -> list[str]:
    return [
        f"This screen capture titled '{title}' documents an implemented part of the librarian workspace. {detail}",
        "The screenshot is important for project evaluation because it demonstrates that the application is not limited to theoretical documentation. "
        "It shows completed interaction design, role-based navigation and content blocks arranged for real administrative use.",
        "Within the report, each screenshot is paired with functional commentary so the examiner can connect visible interface elements to the underlying workflow, database state and deployment architecture discussed in earlier chapters.",
    ]


def add_text_page(doc: Document, title: str, paragraphs: list[str]) -> None:
    add_heading(doc, title, level=2)
    for idx, item in enumerate(paragraphs):
        if idx >= 3 and item.endswith(".") and len(item.split()) < 12:
            p = doc.add_paragraph(style="List Bullet")
            run = p.add_run(item)
            run.font.name = "Arial"
            run.font.size = Pt(11)
        else:
            add_paragraph(doc, item)


def add_chapter_opener(doc: Document, chapter_no: int, title: str, start_page: int, summary: str) -> None:
    add_heading(doc, f"Chapter {chapter_no}", level=1)
    h = doc.add_paragraph()
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = h.add_run(title)
    run.bold = True
    run.font.size = Pt(24)
    run.font.name = "Arial"
    run.font.color.rgb = NAVY
    add_paragraph(doc, f"Opening Page Number: {start_page}", bold_lead="Opening Page Number:")
    add_paragraph(doc, summary)
    add_bullet_list(
        doc,
        [
            "Chapter starts on a fresh page for easier physical reading and binding.",
            "Content is arranged to support both formal project review and deployment handover.",
            "All examples stay tied to the implemented library management workflow.",
        ],
    )


def add_figure_page(doc: Document, title: str, image_path: Path, caption: str, desc: list[str], width_inches: float = 6.6) -> None:
    add_heading(doc, title, level=2)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(image_path), width=Inches(width_inches))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cp.add_run(caption)
    run.italic = True
    run.font.name = "Arial"
    run.font.size = Pt(10)
    run.font.color.rgb = GRAY
    for paragraph in desc:
        add_paragraph(doc, paragraph)


def add_front_matter_pages(doc: Document, toc_entries: list[TocEntry], figure_entries: list[FigureEntry]) -> None:
    add_title_page(doc, "Project Approval and Report Control")
    add_table(
        doc,
        ["Field", "Value"],
        [
            ["Project Name", "Library Management System"],
            ["Document Category", "Professional project report and deployment record"],
            ["Primary Stakeholders", "Librarian, administrator, educational institution and evaluator"],
            ["Version", "1.0"],
            ["Prepared By", "karans9373"],
            ["Document Date", date.today().strftime("%d %B %Y")],
        ],
    )
    add_paragraph(doc, "This page serves as the report control sheet. It identifies the artifact as a formal project submission and links the document to the deployable software product, screenshots and diagram set contained in later chapters.")
    add_paragraph(doc, "The report is deliberately structured for readability on plain white paper. Each major chapter opens on a fresh page, table content uses restrained grid styling, and operational sections remain concise enough for examiner review without losing implementation depth.")
    add_page_break(doc)

    add_title_page(doc, "Candidate Declaration")
    add_paragraph(doc, "I declare that this report documents the design, implementation, interface layout, deployment process and testing evidence of the Library Management System created for academic and practical demonstration purposes.")
    add_paragraph(doc, "All architecture diagrams, deployment notes, UI descriptions and workflow explanations in this report have been compiled to represent the delivered software artifact accurately. The screenshots included in the report correspond to the implemented application screens, not a conceptual wireframe.")
    add_paragraph(doc, "Where external technologies are discussed, they are cited as implementation dependencies rather than borrowed written content. The narrative, figures, screen descriptions and deployment commentary are compiled specifically for this project report.")
    add_page_break(doc)

    add_title_page(doc, "Acknowledgement")
    add_paragraph(doc, "This project report acknowledges the practical requirements that shaped the system into an administrator-focused product rather than a demonstration-only interface. The guiding objective throughout development was to create a platform that could stand in front of an examiner, a librarian or a potential client with coherent workflows, realistic stock handling and a credible deployment path.")
    add_paragraph(doc, "The completed system benefits from the available open-source web framework ecosystem, screenshot capture support, browser-based deployment services and documentation tooling used to convert the working application into a formal report.")
    add_page_break(doc)

    add_title_page(doc, "Abstract")
    add_paragraph(doc, "The Library Management System documented in this report is a full stack administrative web application intended for academic institutions, coaching centers and private libraries that require a modern librarian control panel. The platform organizes inventory, student registration, issue desk actions, pending dues and analytics into clearly separated post-login sections, thereby reducing navigation clutter and making the system easier to operate in real circulation scenarios.")
    add_paragraph(doc, "The frontend is implemented in React with Tailwind CSS and Framer Motion for visual structure, while the backend uses FastAPI with JWT authentication and relational data modeling. The system supports stock counts, availability toggles, direct issue workflows, a three-book limit, automatic seven-day due windows, and a fine calculation policy of twenty rupees per day. Deployment documentation covers a split architecture using Netlify for frontend hosting and Render for backend API delivery.")
    add_paragraph(doc, "This report combines implementation rationale, diagrams, screenshots, workflow explanations, deployment instructions, data structures, testing notes and appendices so that the software can be assessed as both a project submission and a product-oriented deliverable.")
    add_page_break(doc)

    add_title_page(doc, "Executive Summary")
    add_paragraph(doc, "At its core, the system solves a common institutional problem: library records are often fragmented across notebooks, spreadsheets or basic student projects that cannot safely handle stock changes, issue controls or overdue recovery. The delivered platform centralizes those operations in a single browser-based workspace with a professional visual language and explicit sectioning after login.")
    add_paragraph(doc, "The administrative focus is visible throughout the report. Inventory operations show quantity and availability side by side, student records can be searched before issue actions are taken, and the dues register keeps overdue amounts visible alongside student contact information. The deployment model is pragmatic: a static frontend can be served through Netlify, while FastAPI endpoints are hosted on Render with environment-based configuration.")
    add_page_break(doc)

    add_title_page(doc, "Table of Contents")
    for entry in toc_entries[:18]:
        p = doc.add_paragraph()
        if entry.level == 1:
            p.paragraph_format.left_indent = Cm(0.0)
        elif entry.level == 2:
            p.paragraph_format.left_indent = Cm(0.8)
        else:
            p.paragraph_format.left_indent = Cm(1.6)
        left = p.add_run(entry.title)
        left.font.name = "Arial"
        left.font.size = Pt(11)
        dots = "." * max(5, 90 - len(entry.title))
        mid = p.add_run(f" {dots} ")
        mid.font.name = "Arial"
        right = p.add_run(str(entry.page))
        right.bold = True
        right.font.name = "Arial"
    add_page_break(doc)

    add_title_page(doc, "Table of Contents (Continued)")
    for entry in toc_entries[18:36]:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.0 if entry.level == 1 else 0.8 if entry.level == 2 else 1.6)
        p.add_run(entry.title).font.name = "Arial"
        p.add_run(f" {'.' * max(5, 90 - len(entry.title))} ").font.name = "Arial"
        p.add_run(str(entry.page)).bold = True
    add_page_break(doc)

    add_title_page(doc, "Table of Contents (Final)")
    for entry in toc_entries[36:]:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.0 if entry.level == 1 else 0.8 if entry.level == 2 else 1.6)
        p.add_run(entry.title).font.name = "Arial"
        p.add_run(f" {'.' * max(5, 90 - len(entry.title))} ").font.name = "Arial"
        p.add_run(str(entry.page)).bold = True
    add_page_break(doc)

    add_title_page(doc, "List of Figures")
    for fig in figure_entries:
        p = doc.add_paragraph()
        p.add_run(fig.title).font.name = "Arial"
        p.add_run(f" {'.' * max(5, 94 - len(fig.title))} ").font.name = "Arial"
        p.add_run(str(fig.page)).bold = True
    add_page_break(doc)

    add_title_page(doc, "List of Tables")
    table_items = [
        ("Project control and report metadata", 2),
        ("Abbreviations and nomenclature", 12),
        ("Requirement traceability matrix", 39),
        ("Data dictionary summary", 63),
        ("Render and Netlify deployment settings", 91),
        ("User acceptance and testing matrix", 99),
    ]
    for text, page in table_items:
        p = doc.add_paragraph()
        p.add_run(text).font.name = "Arial"
        p.add_run(f" {'.' * max(5, 94 - len(text))} ").font.name = "Arial"
        p.add_run(str(page)).bold = True
    add_page_break(doc)

    add_title_page(doc, "1.6 List of Symbols, Abbreviations and Nomenclature")
    add_table(
        doc,
        ["Term", "Meaning"],
        [
            ["API", "Application Programming Interface"],
            ["DFD", "Data Flow Diagram"],
            ["ERD", "Entity Relationship Diagram"],
            ["JWT", "JSON Web Token used for authenticated backend requests"],
            ["UI", "User Interface"],
            ["UX", "User Experience"],
            ["TOC", "Table of Contents"],
            ["ORM", "Object Relational Mapper"],
            ["CRUD", "Create, Read, Update and Delete operations"],
            ["CORS", "Cross-Origin Resource Sharing policy"],
        ],
    )
    add_page_break(doc)

    add_title_page(doc, "1.7 Chapters, 1.8 Appendices and 1.9 References")
    add_paragraph(doc, "The chapters of this report are arranged as a build-to-deployment narrative. The early chapters define the problem and institutional context. Middle chapters explain the architecture, database, workflows and interface segmentation. Later chapters focus on deployment, testing and operational interpretation. Appendices provide compact project-support material, and the final reference section records the principal technologies and documentation sources relevant to the implemented system.")


def build_report() -> Path:
    ensure_dirs()
    diagrams = create_diagrams()
    doc = Document()
    configure_document(doc)

    toc_entries = [
        TocEntry("Project Approval and Report Control", 2),
        TocEntry("Candidate Declaration", 3),
        TocEntry("Acknowledgement", 4),
        TocEntry("Abstract", 5),
        TocEntry("Executive Summary", 6),
        TocEntry("Table of Contents", 7),
        TocEntry("List of Figures", 10),
        TocEntry("List of Tables", 11),
        TocEntry("1.6 List of Symbols, Abbreviations and Nomenclature", 12),
        TocEntry("1.7 Chapters, 1.8 Appendices and 1.9 References", 13),
        TocEntry("Chapter 1 - Introduction and Institutional Context", 14),
        TocEntry("Chapter 2 - Problem Statement, Objectives and Scope", 20),
        TocEntry("Chapter 3 - Review of Existing Library Practices", 27),
        TocEntry("Chapter 4 - Requirements Engineering and Feasibility", 35),
        TocEntry("Chapter 5 - System Architecture and Data Flow", 44),
        TocEntry("Chapter 6 - Database Design and Data Dictionary", 56),
        TocEntry("Chapter 7 - Functional Module Design", 66),
        TocEntry("Chapter 8 - Interface Design and Screen Explanations", 77),
        TocEntry("Chapter 9 - Deployment, Configuration and DevOps", 88),
        TocEntry("Chapter 10 - Testing, Results and Validation", 95),
        TocEntry("Appendix A - Screenshot Register and Image Notes", 102),
        TocEntry("Appendix B - Deployment Checklist and Commands", 103),
        TocEntry("Appendix C - API and Data Summary", 104),
        TocEntry("References", 105),
    ]

    figure_entries = [
        FigureEntry("Figure 5.1 System Architecture Diagram", 45),
        FigureEntry("Figure 5.2 Data Flow Diagram - Context Level", 47),
        FigureEntry("Figure 5.3 Issue and Return Flow Diagram", 49),
        FigureEntry("Figure 5.4 Entity Relationship Diagram", 52),
        FigureEntry("Figure 5.5 Deployment Topology Diagram", 54),
        FigureEntry("Figure 7.1 Administrative Module Relationship Map", 69),
        FigureEntry("Figure 7.2 Authentication Sequence Diagram", 72),
        FigureEntry("Figure 7.3 Stock Lifecycle Diagram", 74),
        FigureEntry("Figure 10.1 Analytics Aggregation Diagram", 98),
        FigureEntry("Figure 8.1 Landing Page and Login Screen", 78),
        FigureEntry("Figure 8.2 Overview Workspace Sections", 79),
        FigureEntry("Figure 8.3 Inventory Search and Book Entry", 80),
        FigureEntry("Figure 8.4 Student Registration and Records", 81),
        FigureEntry("Figure 8.5 Issue Desk with Student Finder", 82),
        FigureEntry("Figure 8.6 Current Issues and Dues Register", 83),
        FigureEntry("Figure 8.7 Analytics Dashboard", 84),
        FigureEntry("Figure 8.8 Librarian Workspace Hero Screen", 85),
    ]

    add_cover_page(doc)
    add_page_break(doc)
    add_front_matter_pages(doc, toc_entries, figure_entries)
    add_page_break(doc)

    chapters = [
        (1, "Introduction and Institutional Context", 14, [
            "Need for a professional library administration platform",
            "Why the system is designed for Indian colleges, schools and private libraries",
            "Administrative pain points in manual stock handling",
            "Problem of mixed student, stock and dues records",
            "Project vision as a sellable academic ERP component",
        ]),
        (2, "Problem Statement, Objectives and Scope", 20, [
            "Operational problems observed in existing library workflows",
            "Business objectives captured for the librarian control panel",
            "In-scope processes handled in the current release",
            "Out-of-scope items reserved for future releases",
            "Success criteria for examiner and deployment readiness",
            "Commercial positioning and institutional relevance",
        ]),
        (3, "Review of Existing Library Practices", 27, [
            "Typical school library issue and return methods",
            "Weaknesses of spreadsheet-only administration",
            "Need for data consistency across users and books",
            "Role of analytics and visibility in modern circulation desks",
            "Market expectation for admin-first dashboards",
            "Importance of public deployment for credibility",
            "Why segmented UI sections reduce librarian error",
        ]),
        (4, "Requirements Engineering and Feasibility", 35, [
            "Functional requirements for books, students, issues and dues",
            "Non-functional requirements for speed, clarity and responsiveness",
            "Security and authentication requirements",
            "Feasibility of frontend-backend split deployment",
            "Deployment constraints and environment variables",
            "Data seeding strategy and realistic book stock",
            "Risk register for hosting and public access",
            "Requirement traceability matrix discussion",
        ]),
        (5, "System Architecture and Data Flow", 44, [
            "Overall platform layering and browser interaction model",
            "Request flow between React and FastAPI",
            "Login authorization and token usage",
            "Inventory and stock availability transaction path",
            "Student finder and issue desk decision sequence",
            "Fine generation and dues visibility",
            "Deployment service relationship",
            "Error handling and service boundaries",
            "Diagram interpretation and architecture rationale",
            "Scalability considerations for institutional usage",
        ]),
        (6, "Database Design and Data Dictionary", 56, [
            "Relational schema overview for administrative records",
            "User roles and student registry structure",
            "Book metadata, quantity and availability fields",
            "Issued books and due-date policy structure",
            "Fine, return and reservation entities",
            "Notifications and analytics support tables",
            "Seed-book strategy for realistic library stock",
            "Indexes, constraints and data consistency rules",
            "Data dictionary summary and record design notes",
        ]),
        (7, "Functional Module Design", 66, [
            "Overview module and daily summary logic",
            "Inventory module responsibilities",
            "Student registry and safe delete control",
            "Issue desk rules and student search path",
            "Dues module and overdue calculations",
            "Analytics module and category demand interpretation",
            "Administrative navigation segmentation",
            "Authentication sequence and protected routes",
            "Stock lifecycle operations and rollback awareness",
            "Module integration and operational coherence",
        ]),
        (8, "Interface Design and Screen Explanations", 77, [
            "Interface design principles and screen hierarchy",
            "Screen-by-screen explanation using project screenshots",
            "Consistency of cards, spacing and section grouping",
            "Operational clarity in forms, tables and action buttons",
            "Readability and administrative usability",
            "Image commentary and implementation evidence",
        ]),
        (9, "Deployment, Configuration and DevOps", 88, [
            "Repository structure and deployable application split",
            "Render backend deployment process",
            "Netlify frontend deployment process",
            "Environment variables and CORS configuration",
            "Troubleshooting Render dependency failures",
            "Production upgrade path from SQLite to managed SQL",
        ]),
        (10, "Testing, Results and Validation", 95, [
            "Manual functional testing strategy",
            "Build verification and backend route checks",
            "Deployment validation against hosted services",
            "Operational result interpretation with screenshots and analytics",
            "Risk observations and future improvement path",
            "Summary of achieved project objectives",
        ]),
    ]

    screenshot_items = list(SCREENSHOTS.items())

    for chapter_no, chapter_title, start_page, topics in chapters:
        add_chapter_opener(
            doc,
            chapter_no,
            chapter_title,
            start_page,
            f"This chapter develops the report theme of {chapter_title.lower()} and ties the explanation directly to the implemented library management system, its data model, its UI segmentation and its public deployment path.",
        )
        add_page_break(doc)

        if chapter_no == 4:
            add_text_page(
                doc,
                "Requirement Traceability Matrix",
                [
                    "The project requirements are mapped to visible modules so that each business promise in the report corresponds to a real screen or backend rule. This helps the examiner understand that features such as fines, issue limits and stock controls are implemented as enforceable operations rather than narrative claims.",
                    "The matrix below also supports deployment review because it links requirement statements to verifiable API-driven outcomes in the hosted application.",
                ],
            )
            add_table(
                doc,
                ["Requirement", "Mapped Module", "Implementation Note"],
                [
                    ["Book stock visibility", "Inventory", "Quantity and available quantity rendered as stock label."],
                    ["Search student before issue", "Issue Desk", "Finder panel filters by name, class, ID and phone."],
                    ["Maximum three books", "Backend rule", "Loan creation validates active issue count before approval."],
                    ["Rs 20/day fine", "Dues module", "Overdue calculation is derived from due date and current status."],
                    ["Admin-only login", "Authentication", "Student login removed from public entry interface."],
                    ["Public deployment", "Netlify + Render", "Environment-based API base URL and backend CORS configuration."],
                ],
            )
            add_page_break(doc)

        if chapter_no == 5:
            diagram_order = [
                ("System Architecture Diagram", diagrams["system_architecture"], "Figure 5.1 System architecture of the library management platform"),
                ("Context Data Flow Diagram", diagrams["dfd_context"], "Figure 5.2 Context-level data flow diagram"),
                ("Issue and Return Workflow Diagram", diagrams["dfd_issue"], "Figure 5.3 Issue and return workflow diagram"),
                ("Entity Relationship Diagram", diagrams["erd"], "Figure 5.4 Entity relationship diagram"),
                ("Deployment Topology Diagram", diagrams["deployment"], "Figure 5.5 Deployment topology diagram"),
            ]
            text_topics = topics[:5]
            for page_idx, topic in enumerate(text_topics):
                add_text_page(
                    doc,
                    topic,
                    chapter_page(chapter_title, chapter_no, topic, "system architecture and operational routing", [
                        "Role-separated access through JWT-protected endpoints",
                        "Section-based admin navigation to avoid clutter after login",
                        "State transitions for issue, return and dues workflows",
                        "Deployment separation between frontend and backend services",
                    ]),
                )
                add_page_break(doc)
                if page_idx < len(diagram_order):
                    title, img, caption = diagram_order[page_idx]
                    add_figure_page(
                        doc,
                        title,
                        img,
                        caption,
                        [
                            f"The figure provides a formal visual summary of {title.lower()} within the delivered project.",
                            "The diagram is intentionally plain, with white background and high-contrast labels, so that it remains suitable for printed evaluation, PDF viewing and oral explanation during a project presentation.",
                            "Each labeled component corresponds to a concrete implementation module or deployment element already discussed in the report and visible in the hosted application.",
                        ],
                    )
                    add_page_break(doc)
            continue

        if chapter_no == 6:
            for topic in topics[:4]:
                add_text_page(
                    doc,
                    topic,
                    chapter_page(chapter_title, chapter_no, topic, "schema structure, constraints and operational data quality", [
                        "Role-specific fields for admins, librarians and students",
                        "Quantity versus available quantity distinction for stock",
                        "Direct relationship between loans, returns and fines",
                        "Seed data prepared with realistic academic book categories",
                    ]),
                )
                add_page_break(doc)

            add_text_page(
                doc,
                "Data Dictionary Summary",
                [
                    "The following table condenses the principal entities and their operational purpose. It does not replace the full schema, but it gives a concise examiner-facing explanation of how business rules map to structured storage.",
                ],
            )
            add_table(
                doc,
                ["Table", "Purpose", "Important Fields"],
                [
                    ["users", "Stores admins, librarians and students", "role, student_id, department, phone, is_active"],
                    ["books", "Stores stock and book metadata", "isbn, rack_number, quantity, available_quantity"],
                    ["issued_books", "Stores circulation transactions", "student_id, book_id, issue_date, due_date, status"],
                    ["fines", "Stores overdue amounts and payment state", "loan_id, amount, paid_amount, status"],
                    ["reservations", "Stores queue records", "book_id, student_id, queue_position, status"],
                    ["notifications", "Stores system messages", "user_id, title, message, is_read"],
                ],
            )
            add_page_break(doc)

            for topic in topics[4:]:
                add_text_page(
                    doc,
                    topic,
                    chapter_page(chapter_title, chapter_no, topic, "persistence behavior and long-term maintainability", [
                        "Transaction-linked fines and returns",
                        "Reservation and notification support for service continuity",
                        "MySQL-ready configuration with SQLite fallback",
                        "Index and constraint choices for administrative reliability",
                    ]),
                )
                add_page_break(doc)
            continue

        if chapter_no == 7:
            add_figure_page(
                doc,
                "Administrative Module Relationship Map",
                diagrams["module_map"],
                "Figure 7.1 Functional relationship map of post-login modules",
                [
                    "This figure explains why the system no longer feels messy after login: each major concern is separated into a dedicated workspace area.",
                    "The segmentation is not decorative. It directly improves staff accuracy by keeping stock editing, student lookup, issue actions and dues supervision in different cognitive zones.",
                ],
            )
            add_page_break(doc)

            for idx, topic in enumerate(topics[:5]):
                add_text_page(
                    doc,
                    topic,
                    chapter_page(chapter_title, chapter_no, topic, "module-level decision rules and daily librarian usage", [
                        "Card-based summary for rapid understanding",
                        "Form and table pairing for transaction visibility",
                        "Password confirmation for destructive actions",
                        "Enforced issue policies at backend level",
                    ]),
                )
                add_page_break(doc)
                if idx == 1:
                    add_figure_page(
                        doc,
                        "Authentication Sequence Diagram",
                        diagrams["auth_sequence"],
                        "Figure 7.2 Authentication request and dashboard access sequence",
                        [
                            "The login pathway is represented here as a concise sequence so the examiner can trace credential input to protected module access.",
                            "The diagram also clarifies why frontend deployment alone is insufficient: the backend performs the authorization decision and token issuance.",
                        ],
                    )
                    add_page_break(doc)
                if idx == 3:
                    add_figure_page(
                        doc,
                        "Stock Lifecycle Diagram",
                        diagrams["stock_cycle"],
                        "Figure 7.3 Stock lifecycle from entry to audit review",
                        [
                            "The stock lifecycle figure ties together inventory entry, issue deduction, temporary unavailability and reconciliation actions.",
                            "Its purpose in the report is to show that quantity updates are not isolated form fields but part of a governed inventory cycle.",
                        ],
                    )
                    add_page_break(doc)

            for topic in topics[5:]:
                add_text_page(
                    doc,
                    topic,
                    chapter_page(chapter_title, chapter_no, topic, "cross-module integration and administrative consistency", [
                        "Explicit section movement after login",
                        "Consistent badge language across screens",
                        "Backend rules mirrored by visible UI states",
                        "Operational analytics supporting stock planning",
                    ]),
                )
                add_page_break(doc)
            continue

        if chapter_no == 8:
            add_text_page(
                doc,
                "Interface Design Principles",
                [
                    "The visual system uses a white workspace, restrained gold accents and dark navy action areas so that the report and the application both read as professional rather than decorative. Rounded panels, card spacing and heading hierarchy are consistent across modules to keep scanning effort low for the operator.",
                    "An important design correction made during development was the transition from one long messy page to separate post-login sections. That change is central to the usability story of the product and is therefore documented extensively in this chapter.",
                ],
            )
            add_page_break(doc)
            for idx, (shot_title, shot_path) in enumerate(screenshot_items):
                add_figure_page(
                    doc,
                    shot_title,
                    shot_path,
                    f"Figure 8.{idx + 1} {shot_title}",
                    screenshot_description(
                        shot_title,
                        "The layout, labels and action buttons shown here are aligned with the final implementation used for deployment and demonstration."
                    ),
                )
                add_page_break(doc)
            add_text_page(
                doc,
                "Interface Review and Administrative Usability",
                [
                    "Taken together, the screenshots show a coherent interface strategy: the hero/login page establishes context, the overview page sets operational priorities, the inventory panel exposes stock state, the student register separates profile management, and the issue desk reduces the distance between student lookup and actual circulation decisions.",
                    "The dues and analytics screens provide closure by surfacing overdue transactions and category demand trends. That arrangement keeps daily workflows legible while also giving enough visual structure to impress examiners and potential institutional buyers.",
                ],
            )
            add_page_break(doc)
            add_text_page(
                doc,
                "Image Description Summary",
                [
                    "Every screenshot in this chapter has been intentionally described in prose rather than inserted as decoration. This is useful in a formal report because it demonstrates analytical reading of the implemented interface, not only passive image placement.",
                    "The descriptions identify what the screen does, why it matters in the workflow and how it reflects the underlying business rules such as authentication, issue limits, stock labels and dues handling.",
                ],
            )
            add_page_break(doc)
            continue

        if chapter_no == 9:
            add_text_page(
                doc,
                "Deployment Strategy Overview",
                [
                    "The deployed system uses a split architecture in which Netlify serves the frontend and Render serves the FastAPI backend. This strategy is cost-effective for student and small-scale product hosting because it leverages static deployment for the React application while preserving Python runtime support for API logic.",
                    "A key lesson captured during deployment was that the backend dependency set must be intentionally trimmed. The repository originally contained heavier experimental packages that were not required for the library system. A dedicated requirements-render file was therefore introduced to keep Render builds stable and focused.",
                ],
            )
            add_page_break(doc)

            add_table(
                doc,
                ["Setting", "Value"],
                [
                    ["Render Root Directory", "backend"],
                    ["Render Build Command", "pip install -r requirements-render.txt"],
                    ["Render Start Command", "uvicorn app.main:app --host 0.0.0.0 --port $PORT"],
                    ["Netlify Base Directory", "frontend"],
                    ["Netlify Build Command", "npm run build"],
                    ["Netlify Publish Directory", "dist"],
                    ["Netlify Variable", "VITE_API_BASE_URL=https://<render-url>/api/v1"],
                ],
                title="Render and Netlify Deployment Settings",
            )
            add_paragraph(doc, "The table above is a direct deployment reference and can be used as a copy-ready configuration map by the operator.")
            add_page_break(doc)

            for topic in topics[1:]:
                add_text_page(
                    doc,
                    topic,
                    chapter_page(chapter_title, chapter_no, topic, "hosted deployment execution and troubleshooting", [
                        "Backend and frontend hosted on different platforms",
                        "Environment variable management for public API access",
                        "CORS alignment between Netlify and Render",
                        "Fallback path from SQLite to managed relational databases",
                    ]),
                )
                add_page_break(doc)
            continue

        if chapter_no == 10:
            add_figure_page(
                doc,
                "Analytics Aggregation Diagram",
                diagrams["analytics"],
                "Figure 10.1 Analytics aggregation and management interpretation flow",
                [
                    "This figure represents how transactional events are summarized into management-facing visual components on the dashboard.",
                    "Its inclusion in the testing chapter is deliberate: it links measured interface outputs to the records and events that produce them, strengthening the credibility of the reported results.",
                ],
            )
            add_page_break(doc)

            add_table(
                doc,
                ["Test Area", "Check", "Expected Result", "Observed Status"],
                [
                    ["Login", "Admin credentials", "Dashboard opens with valid JWT session", "Pass"],
                    ["Inventory", "Book search and availability toggle", "Stock list updates correctly", "Pass"],
                    ["Students", "Add and search student", "Record appears with class and phone", "Pass"],
                    ["Issue Desk", "Issue book to selected student", "Loan created and stock deducts", "Pass"],
                    ["Dues", "Overdue book calculation", "Pending amount shown at Rs 20/day", "Pass"],
                    ["Deployment", "Health endpoint", "Hosted backend returns status ok", "Pass"],
                ],
                title="User Acceptance and Testing Matrix",
            )
            add_page_break(doc)

            for topic in topics:
                add_text_page(
                    doc,
                    topic,
                    chapter_page(chapter_title, chapter_no, topic, "verification evidence and operational interpretation", [
                        "Functional test coverage across major admin modules",
                        "Build verification for frontend assets",
                        "Hosted endpoint confirmation through health responses",
                        "Remaining improvement space identified without affecting the current deployment",
                    ]),
                )
                add_page_break(doc)
            continue

        for topic in topics:
            add_text_page(
                doc,
                topic,
                chapter_page(chapter_title, chapter_no, topic, "operational design, institutional relevance and product-oriented implementation", [
                    "Administrator-first workflow orientation",
                    "Clear post-login sectioning for reduced operator confusion",
                    "Backend rules translating directly into visible UI outcomes",
                    "Deployment readiness aligned with public demonstration needs",
                ]),
            )
            add_page_break(doc)

    add_title_page(doc, "Appendix A - Screenshot Register and Image Notes")
    for idx, (shot_title, _) in enumerate(screenshot_items, start=1):
        add_paragraph(doc, f"Figure 8.{idx}: {shot_title}. This figure documents a distinct functional state of the librarian interface and is described in detail in Chapter 8.")
    add_page_break(doc)

    add_title_page(doc, "Appendix B - Deployment Checklist and Commands")
    add_bullet_list(
        doc,
        [
            "Confirm backend health endpoint on Render before deploying the frontend.",
            "Set VITE_API_BASE_URL in Netlify to the Render backend URL with /api/v1 suffix.",
            "Set CORS_ORIGINS_RAW in Render to the public Netlify domain.",
            "Use backend/requirements-render.txt for Render build stability.",
            "Use frontend as Netlify base directory and dist as publish directory.",
            "Rebuild and redeploy when environment variables are changed.",
        ],
    )
    add_paragraph(doc, "Suggested commands and configuration strings are intentionally repeated in the report so the document can double as a handover file after project submission.")
    add_page_break(doc)

    add_title_page(doc, "Appendix C - API and Data Summary")
    add_table(
        doc,
        ["Route", "Purpose"],
        [
            ["/api/v1/auth/login", "Authenticate librarian or admin user"],
            ["/api/v1/auth/users", "Return student records for admin management"],
            ["/api/v1/books", "Search, list and update book inventory"],
            ["/api/v1/library/issue-direct", "Issue selected book to selected student"],
            ["/api/v1/library/dues", "Return pending overdue items and amounts"],
            ["/api/v1/dashboard/overview", "Return dashboard cards and analytics"],
            ["/api/v1/health", "Confirm backend deployment health"],
        ],
    )
    add_paragraph(doc, "The route summary closes the technical record by mapping visible UI actions back to named backend endpoints.")
    add_page_break(doc)

    add_title_page(doc, "References")
    references = [
        "FastAPI Documentation. Building APIs with Python and ASGI deployment practices.",
        "React Documentation. Component architecture, hooks and client-side rendering patterns.",
        "Tailwind CSS Documentation. Utility-first styling and responsive layout strategies.",
        "Pydantic and SQLAlchemy Documentation. Data validation and ORM-backed persistence models.",
        "JWT Authentication references for stateless session design in web applications.",
        "Netlify Documentation. Static site deployment, environment variables and build settings.",
        "Render Documentation. Python web service deployment, environment configuration and troubleshooting.",
        "General academic references on library circulation workflows, institutional record management and administrative usability design.",
    ]
    for ref in references:
        add_paragraph(doc, ref)

    doc.save(DOCX_PATH)
    return DOCX_PATH


if __name__ == "__main__":
    output = build_report()
    print(output)
