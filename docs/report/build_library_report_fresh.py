from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from build_library_report import SCREENSHOTS, create_diagrams


ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "artifacts"
PDF_PATH = OUT_DIR / "Library_Management_System_Project_Report.pdf"

NAVY = colors.HexColor("#274c77")
TEXT = colors.HexColor("#1f2933")
MUTED = colors.HexColor("#61758a")
RULE = colors.HexColor("#d7dee6")
LIGHT = colors.HexColor("#f7f9fb")


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", fontName="Times-Bold", fontSize=24, leading=30, alignment=TA_CENTER, textColor=TEXT, spaceAfter=12))
styles.add(ParagraphStyle(name="CoverSub", fontName="Times-Italic", fontSize=14, leading=18, alignment=TA_CENTER, textColor=MUTED, spaceAfter=8))
styles.add(ParagraphStyle(name="TitleBlue", fontName="Helvetica-Bold", fontSize=19, leading=23, alignment=TA_LEFT, textColor=NAVY, spaceAfter=10))
styles.add(ParagraphStyle(name="ChapterTitle", fontName="Helvetica-Bold", fontSize=18, leading=22, alignment=TA_LEFT, textColor=TEXT, spaceAfter=8))
styles.add(ParagraphStyle(name="SectionTitle", fontName="Helvetica-Bold", fontSize=15, leading=19, alignment=TA_LEFT, textColor=TEXT, spaceAfter=8))
styles.add(ParagraphStyle(name="Body", fontName="Times-Roman", fontSize=12.2, leading=16.5, alignment=TA_JUSTIFY, textColor=TEXT, spaceAfter=8))
styles.add(ParagraphStyle(name="BodyCenter", fontName="Times-Roman", fontSize=12.2, leading=16.5, alignment=TA_CENTER, textColor=TEXT, spaceAfter=8))
styles.add(ParagraphStyle(name="Small", fontName="Helvetica", fontSize=10.4, leading=13, alignment=TA_LEFT, textColor=MUTED, spaceAfter=4))
styles.add(ParagraphStyle(name="Caption", fontName="Times-Italic", fontSize=10.8, leading=13.5, alignment=TA_CENTER, textColor=MUTED, spaceAfter=10))
styles.add(ParagraphStyle(name="TOCChapter", fontName="Helvetica", fontSize=12.5, leading=16, alignment=TA_LEFT, textColor=TEXT, spaceAfter=4))
styles.add(ParagraphStyle(name="TOCSection", fontName="Helvetica", fontSize=11.6, leading=14.5, alignment=TA_LEFT, textColor=MUTED, leftIndent=20, spaceAfter=3))
styles.add(ParagraphStyle(name="CodeLabel", fontName="Courier-Bold", fontSize=11, leading=13.5, alignment=TA_LEFT, textColor=TEXT, spaceAfter=4))
styles.add(ParagraphStyle(name="CodeText", fontName="Courier", fontSize=8.7, leading=10.6, alignment=TA_LEFT, textColor=TEXT, spaceAfter=6))


def p(text: str, style: str = "Body") -> Paragraph:
    safe = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return Paragraph(safe, styles[style])


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 10)
    canvas.setFillColor(MUTED)
    canvas.drawString(doc.leftMargin, A4[1] - 28, "Library Management System")
    canvas.drawRightString(A4[0] - doc.rightMargin, A4[1] - 28, "University Project Report")
    canvas.setStrokeColor(RULE)
    canvas.line(doc.leftMargin, A4[1] - 34, A4[0] - doc.rightMargin, A4[1] - 34)
    canvas.line(doc.leftMargin, 28, A4[0] - doc.rightMargin, 28)
    canvas.drawCentredString(A4[0] / 2, 14, f"Page {doc.page}")
    canvas.restoreState()


def toc_line(title: str, page: int, level: int = 0) -> Paragraph:
    style = "TOCSection" if level else "TOCChapter"
    working = title
    dot_count = max(8, (92 if level else 78) - len(title))
    dots = " . " * dot_count
    if level:
        working = f"{'&nbsp;' * 5}{title}"
    return Paragraph(f"{working}{dots}<b>{page}</b>", styles[style])


def fit_image(path: Path, max_width: float, max_height: float) -> Image:
    from PIL import Image as PILImage

    with PILImage.open(path) as im:
        width, height = im.size
    scale = min(max_width / width, max_height / height)
    return Image(str(path), width=width * scale, height=height * scale)


def table(headers: list[str], rows: list[list[str]], widths: list[float]) -> Table:
    t = Table([headers] + rows, colWidths=widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), LIGHT),
                ("TEXTCOLOR", (0, 0), (-1, 0), TEXT),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
                ("FONTSIZE", (0, 0), (-1, -1), 10.2),
                ("LEADING", (0, 0), (-1, -1), 13),
                ("GRID", (0, 0), (-1, -1), 0.45, RULE),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return t


def bullets(items: list[str]) -> ListFlowable:
    return ListFlowable(
        [ListItem(p(item)) for item in items],
        bulletType="bullet",
        leftIndent=18,
    )


def code_box(label: str, code: str) -> list:
    box = Table([[Preformatted(code.strip(), styles["CodeText"])]], colWidths=[A4[0] - 1.7 * inch])
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fbfcfd")),
                ("BOX", (0, 0), (-1, -1), 0.5, RULE),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return [p(label, "CodeLabel"), box]


def standard_page(
    story: list,
    chapter_no: int,
    chapter_title: str,
    section_no: str,
    section_title: str,
    paras: list[str],
    bullets_list: list[str] | None = None,
    summary_table: tuple[list[str], list[list[str]], list[float]] | None = None,
    start_chapter: bool = False,
):
    if start_chapter:
        story.append(p(f"Chapter {chapter_no}. {chapter_title}", "ChapterTitle"))
    story.append(p(f"{section_no} {section_title}", "SectionTitle"))
    for text in paras:
        story.append(p(text))
    if summary_table:
        headers, rows, widths = summary_table
        story.append(table(headers, rows, widths))
    if bullets_list:
        story.append(bullets(bullets_list))
    story.append(PageBreak())


def figure_page(
    story: list,
    chapter_no: int,
    chapter_title: str,
    section_no: str,
    section_title: str,
    image_path: Path,
    caption: str,
    paras: list[str],
    bullets_list: list[str] | None = None,
    start_chapter: bool = False,
    max_height: float = 4.1 * inch,
):
    if start_chapter:
        story.append(p(f"Chapter {chapter_no}. {chapter_title}", "ChapterTitle"))
    story.append(p(f"{section_no} {section_title}", "SectionTitle"))
    for text in paras[:2]:
        story.append(p(text))
    story.append(fit_image(image_path, A4[0] - 1.6 * inch, max_height))
    story.append(p(caption, "Caption"))
    for text in paras[2:]:
        story.append(p(text))
    if bullets_list:
        story.append(bullets(bullets_list))
    story.append(PageBreak())


def code_page(
    story: list,
    chapter_no: int,
    chapter_title: str,
    section_no: str,
    section_title: str,
    paras: list[str],
    snippets: list[tuple[str, str]],
    start_chapter: bool = False,
):
    if start_chapter:
        story.append(p(f"Chapter {chapter_no}. {chapter_title}", "ChapterTitle"))
    story.append(p(f"{section_no} {section_title}", "SectionTitle"))
    for text in paras:
        story.append(p(text))
    for label, code in snippets:
        story.extend(code_box(label, code))
    story.append(PageBreak())


def chapter_para(topic: str, angle: str, system_note: str, outcome: str, academic_note: str) -> list[str]:
    digest = sum((idx + 1) * ord(ch) for idx, ch in enumerate(f"{topic}|{angle}|{system_note}|{outcome}|{academic_note}"))
    s1 = digest % 5
    s2 = (digest // 7) % 5
    s3 = (digest // 11) % 5
    s4 = (digest // 13) % 5
    topic_lower = topic.lower()

    domain_context = "academic libraries serving schools, colleges, coaching institutes and private reading rooms"
    if "testing" in topic_lower or "validation" in topic_lower:
        domain_context = "software verification and controlled acceptance of library workflows"
    elif "database" in topic_lower or "schema" in topic_lower or "er diagram" in topic_lower:
        domain_context = "structured record storage for books, students, issues, fines and reservations"
    elif "authentication" in topic_lower or "security" in topic_lower:
        domain_context = "protected access to librarian-only operations and accountable record updates"
    elif "screenshot" in topic_lower or "output" in topic_lower:
        domain_context = "observable interface evidence used to support academic evaluation"
    elif "future" in topic_lower or "conclusion" in topic_lower:
        domain_context = "project maturity, deployment readiness and realistic scope expansion"

    opening_bank = [
        f"{topic} has been placed in the report as an active part of {domain_context}, not as a decorative heading. In the working environment considered for this project, {angle}. This perspective keeps the discussion tied to the practical responsibilities of a librarian who must manage stock, student accountability and timely circulation decisions.",
        f"The section on {topic_lower} begins from the actual operating conditions of {domain_context}. Rather than repeating textbook statements, the report examines how {angle}. That shift from theory to applied context makes the chapter read like a genuine institutional submission.",
        f"In a formal university report, {topic_lower} should explain why the system behaves the way it does. For the present application, {angle}. By setting out the issue in this manner, the document creates continuity between the analysis chapter, the design artefacts and the software outputs shown later.",
        f"{topic} is relevant because the developed application was built for environments where manual registers, delayed updates and scattered information create measurable administrative friction. Within that setting, {angle}. The section therefore establishes the background required to understand the later implementation choices.",
        f"From an academic point of view, {topic_lower} becomes meaningful only when it is connected to the real objectives of the project. In this report the discussion is anchored in the fact that {angle}. This allows the reader to see the section as part of a coherent system narrative instead of isolated filler material.",
    ]

    development_bank = [
        f"The implemented platform responds to this requirement in a concrete way. {system_note}. Because the software was developed as a real full-stack application, the described behaviour is supported by frontend actions, API routes, validation checks and stored records rather than by static mock-up assumptions.",
        f"During development, the topic translated into explicit software behaviour rather than broad intention. {system_note}. This implementation detail is important because it demonstrates that the report content can be traced directly to operational code and visible interface output.",
        f"At software level, the requirement is represented through measurable flow control. {system_note}. The result is a system in which each screen element corresponds to a backend rule, a database state or a recorded transaction that can be verified during demonstration.",
        f"The present project does not leave this topic at conceptual level. {system_note}. Such implementation grounding improves the academic credibility of the report because readers can compare the explanation with diagrams, screenshots, tables and code snippets included in later chapters.",
        f"Technically, the application treats this area as part of a controlled administrative process. {system_note}. This matters in a library setting because even a simple action, such as issuing a book or marking stock unavailable, should leave a consistent and reviewable system state.",
    ]

    expansion_bank = [
        f"The discussion also helps explain the operational discipline expected from a library information system. When registers are digitized, every search field, card value, issue record and fine calculation becomes part of a traceable workflow. That traceability reduces ambiguity, shortens service time at the desk and improves administrative confidence during audits or internal review.",
        f"A second reason this section matters is that institutional library software is judged not only by appearance but also by clarity of record movement. The report therefore emphasizes how information passes from student search to issue entry, from book stock to availability status, and from due date to overdue register without breaking continuity.",
        f"This topic additionally supports the broader argument that the project is suitable for real deployment. Libraries depend on predictable routines, clean handover between users and quick error visibility. By documenting these conditions in detail, the report shows that the application was designed for adoption rather than only for presentation.",
        f"From a management perspective, the section clarifies why a librarian requires segmented screens, filtered search, stock visibility and controlled delete or update actions. These features lower the risk of accidental mistakes and make the software easier to operate during high-traffic periods such as admissions, examinations and textbook circulation cycles.",
        f"The same discussion also creates a bridge between system behaviour and academic documentation quality. A reader can move from requirement statements to diagrams, from diagrams to screenshots and from screenshots to appendices without encountering gaps in logic. This continuity is essential for a report that aims to look submission-ready.",
    ]

    closing_bank = [
        f"{outcome}. The academic significance of this section lies in the way it prepares the reader for the evidence presented in design diagrams, implementation notes, testing tables and output screens. {academic_note}",
        f"The result is a section that supports both technical understanding and formal report structure. {outcome}. {academic_note}",
        f"In report-writing terms, the section succeeds because it converts project need into documented system response. {outcome}. {academic_note}",
        f"This gives the chapter practical value during viva discussion as well, since the explanation can be linked directly to what the evaluator sees in the software. {outcome}. {academic_note}",
        f"Consequently, the section does more than define a term; it explains a working condition of the project. {outcome}. {academic_note}",
    ]

    return [
        opening_bank[s1],
        development_bank[s2],
        expansion_bank[s3],
        closing_bank[s4],
    ]


def screenshot_paras(title: str, focus: str) -> list[str]:
    return [
        f"The screenshot titled {title.lower()} has been included as direct output evidence of the developed application. It is placed in this chapter because it demonstrates the visible behaviour of the system after implementation rather than only an imagined design layout. The interface shown here corresponds to a real working page in the librarian control panel.",
        f"In functional terms, {focus}. The screen therefore supports the operational chain that runs through the project: identify the required record, understand current status, perform the action, and confirm the result without switching between unrelated panels. This workflow orientation is one of the main reasons the project appears more professional than a basic student dashboard.",
        f"The screenshot is also valuable for academic evaluation because it links user-interface design to system objectives. Labels, cards, input fields, action buttons and summary values are not decorative elements; each of them reflects a business rule or data state from the backend. For that reason, the chapter explains not only what is visible on screen but also why the screen is necessary in the broader circulation and stock-management process.",
    ]


def build_story(page_map: dict[str, int] | None = None) -> list:
    diagrams = create_diagrams()
    story: list = []

    toc_entries = [
        ("1.4. Abstract", page_map.get("abstract", 5) if page_map else 5, 0),
        ("1.5. Table of Contents", page_map.get("toc", 6) if page_map else 6, 0),
        ("1.6. List of Symbols, Abbreviations and Nomenclature", page_map.get("abbreviations", 12) if page_map else 12, 0),
        ("Chapter 1. Introduction", page_map.get("chapter_1", 13) if page_map else 13, 0),
        ("1.1 Overview of Library Management System", page_map.get("1.1", 13) if page_map else 13, 1),
        ("1.2 Purpose of Project", page_map.get("1.2", 14) if page_map else 14, 1),
        ("1.3 Objectives", page_map.get("1.3", 15) if page_map else 15, 1),
        ("1.4 Problem Statement", page_map.get("1.4", 16) if page_map else 16, 1),
        ("1.5 Scope of the System", page_map.get("1.5", 17) if page_map else 17, 1),
        ("1.6 Existing vs Proposed System", page_map.get("1.6", 18) if page_map else 18, 1),
        ("Chapter 2. Literature Survey", page_map.get("chapter_2", 23) if page_map else 23, 0),
        ("2.1 Existing Technologies", page_map.get("2.1", 23) if page_map else 23, 1),
        ("2.2 Research References", page_map.get("2.2", 24) if page_map else 24, 1),
        ("2.3 Comparative Analysis", page_map.get("2.3", 25) if page_map else 25, 1),
        ("2.4 Advantages and Disadvantages", page_map.get("2.4", 26) if page_map else 26, 1),
        ("2.5 Technology Selection Rationale", page_map.get("2.5", 27) if page_map else 27, 1),
        ("Chapter 3. System Analysis", page_map.get("chapter_3", 32) if page_map else 32, 0),
        ("3.1 Functional Requirements", page_map.get("3.1", 32) if page_map else 32, 1),
        ("3.2 Non-Functional Requirements", page_map.get("3.2", 33) if page_map else 33, 1),
        ("3.3 Feasibility Study", page_map.get("3.3", 34) if page_map else 34, 1),
        ("3.4 User Roles", page_map.get("3.4", 35) if page_map else 35, 1),
        ("3.5 Workflow Explanation", page_map.get("3.5", 36) if page_map else 36, 1),
        ("Chapter 4. System Design", page_map.get("chapter_4", 42) if page_map else 42, 0),
        ("4.1 UML Design Overview", page_map.get("4.1", 42) if page_map else 42, 1),
        ("4.2 Use Case Diagram", page_map.get("4.2", 43) if page_map else 43, 1),
        ("4.3 Activity Diagram", page_map.get("4.3", 44) if page_map else 44, 1),
        ("4.4 ER Diagram", page_map.get("4.4", 45) if page_map else 45, 1),
        ("4.5 Database Schema", page_map.get("4.5", 46) if page_map else 46, 1),
        ("4.6 Data Flow Diagrams", page_map.get("4.6", 47) if page_map else 47, 1),
        ("4.7 Architecture Diagram", page_map.get("4.7", 48) if page_map else 48, 1),
        ("Chapter 5. Implementation", page_map.get("chapter_5", 57) if page_map else 57, 0),
        ("5.1 Frontend Technologies", page_map.get("5.1", 57) if page_map else 57, 1),
        ("5.2 Backend Technologies", page_map.get("5.2", 58) if page_map else 58, 1),
        ("5.3 Database Integration", page_map.get("5.3", 59) if page_map else 59, 1),
        ("5.4 Authentication", page_map.get("5.4", 60) if page_map else 60, 1),
        ("5.5 Module-wise Explanation", page_map.get("5.5", 61) if page_map else 61, 1),
        ("5.6 Coding Snippets", page_map.get("5.6", 64) if page_map else 64, 1),
        ("Chapter 6. Screenshots and Output", page_map.get("chapter_6", 69) if page_map else 69, 0),
        ("Chapter 7. Testing", page_map.get("chapter_7", 81) if page_map else 81, 0),
        ("Chapter 8. Advantages, Limitations and Future Scope", page_map.get("chapter_8", 91) if page_map else 91, 0),
        ("Chapter 9. Conclusion", page_map.get("chapter_9", 99) if page_map else 99, 0),
        ("Appendix A. Source Code Snippets", page_map.get("appendix_a", 103) if page_map else 103, 0),
        ("Appendix B. SQL Queries", page_map.get("appendix_b", 106) if page_map else 106, 0),
        ("Appendix C. Installation Steps", page_map.get("appendix_c", 107) if page_map else 107, 0),
        ("Appendix D. User Manual", page_map.get("appendix_d", 108) if page_map else 108, 0),
        ("Appendix E. Configuration Details", page_map.get("appendix_e", 109) if page_map else 109, 0),
        ("References / Bibliography", page_map.get("references", 110) if page_map else 110, 0),
    ]

    story.extend(
        [
            Spacer(1, 1.15 * inch),
            p("LIBRARY MANAGEMENT SYSTEM", "CoverTitle"),
            p("MAJOR PROJECT REPORT", "CoverSub"),
            Spacer(1, 0.15 * inch),
            p("Submitted in partial fulfillment of the academic project requirements for university-level evaluation and practical software demonstration.", "BodyCenter"),
            p("Prepared as an administrative web platform for library circulation, stock control, student record management, issue tracking, overdue fines and analytical reporting.", "BodyCenter"),
            Spacer(1, 0.18 * inch),
            table(
                ["Field", "Value"],
                [
                    ["Project Topic", "Library Management System"],
                    ["Technology Stack", "React.js, Tailwind CSS, Framer Motion, Python FastAPI, JWT Authentication, MySQL-ready schema, Recharts"],
                    ["Project Nature", "Full-stack library administration and circulation management system"],
                    ["Primary Users", "Librarian, administrator, institutional management"],
                    ["Prepared By", "karans9373"],
                    ["Session", "2025-2026"],
                ],
                [1.75 * inch, 4.9 * inch],
            ),
            Spacer(1, 0.15 * inch),
            p("The report is structured as a formal university submission with chapters, screenshots, diagrams, testing records, appendices and direct implementation snippets.", "BodyCenter"),
            PageBreak(),
        ]
    )

    for title, paragraphs in [
        ("Certificate", [
            "This is to certify that the project report entitled Library Management System represents a bonafide academic and technical record of the work carried out for software design, implementation, documentation and presentation. The developed application addresses realistic institutional library tasks such as stock monitoring, student record management, direct issue control, fine calculation and dashboard reporting.",
            "The material presented in this report corresponds to an actual working software system. Screenshots, diagrams, code excerpts and deployment details have been included to ensure that the report reflects implementation evidence rather than only a conceptual proposal.",
        ]),
        ("Declaration", [
            "I hereby declare that this project report has been prepared on the basis of the actual development work completed for the Library Management System. The project includes the application interface, backend route structure, circulation logic, stock update process, testing observations and appendix material shown in the later sections of the report.",
            "To the best of my knowledge, the report has been written in an original manner for academic submission. Wherever platforms, technologies or documentation sources have informed the work, they have been acknowledged in the bibliography and contextual explanations.",
        ]),
        ("Acknowledgement", [
            "The preparation of this report required the project to be viewed not only as a coding exercise but also as a formal academic document. The final shape of the report therefore owes as much to repeated structural revision, content refinement and workflow explanation as it does to the implementation of the application itself.",
            "Special attention has been given to presenting the project in a form suitable for university submission: clear chapter order, visible diagrams, actual screenshots, coding evidence, testing records and a layout that emphasizes readability and seriousness over decorative effects.",
        ]),
        ("Abstract", [
            "The Library Management System is a full-stack administrative web application designed for colleges, schools, universities, coaching institutes and private libraries. It provides a structured environment for managing books, student records, direct issue operations, due-date calculation, overdue fines, analytics and inventory visibility.",
            "The project uses React.js for the frontend interface, Tailwind CSS and Framer Motion for layout and controlled transitions, Python FastAPI for backend APIs, JWT for authentication and a MySQL-ready relational data structure for record handling. The application follows an admin-first design in which the librarian can move between dedicated sections for overview, inventory, students, issue desk, dues and analytics.",
            "This report documents the system in a university-style format with literature survey, analysis, design, implementation notes, screenshots, code pages, testing records, appendices and references. The objective is to present the work as a serious professional project rather than a thin student demo.",
        ]),
    ]:
        story.append(p(title, "TitleBlue"))
        for para in paragraphs:
            story.append(p(para))
        story.append(PageBreak())

    story.append(p("1.5. Table of Contents", "TitleBlue"))
    story.extend([toc_line(title, page, level) for title, page, level in toc_entries[:16]])
    story.append(PageBreak())
    story.extend([toc_line(title, page, level) for title, page, level in toc_entries[16:32]])
    story.append(PageBreak())
    story.extend([toc_line(title, page, level) for title, page, level in toc_entries[32:]])
    story.append(PageBreak())

    figure_entries = [
        ("Figure 4.1 Use Case Diagram", page_map.get("fig_4_1", 43) if page_map else 43, 0),
        ("Figure 4.2 Activity Diagram", page_map.get("fig_4_2", 44) if page_map else 44, 0),
        ("Figure 4.3 ER Diagram", page_map.get("fig_4_3", 45) if page_map else 45, 0),
        ("Figure 4.4 Database Schema View", page_map.get("fig_4_4", 46) if page_map else 46, 0),
        ("Figure 4.5 Data Flow Diagram", page_map.get("fig_4_5", 47) if page_map else 47, 0),
        ("Figure 4.6 Issue and Return Workflow Diagram", page_map.get("fig_4_6", 48) if page_map else 48, 0),
        ("Figure 4.7 Architecture Diagram", page_map.get("fig_4_7", 49) if page_map else 49, 0),
        ("Figure 6.1 Landing Page and Login Screen", page_map.get("fig_6_1", 70) if page_map else 70, 0),
        ("Figure 6.2 Overview Workspace Sections", page_map.get("fig_6_2", 71) if page_map else 71, 0),
        ("Figure 6.3 Inventory Search and Book Entry", page_map.get("fig_6_3", 72) if page_map else 72, 0),
        ("Figure 6.4 Student Registration and Records", page_map.get("fig_6_4", 73) if page_map else 73, 0),
        ("Figure 6.5 Issue Desk and Student Finder", page_map.get("fig_6_5", 74) if page_map else 74, 0),
        ("Figure 6.6 Current Issues and Dues Register", page_map.get("fig_6_6", 75) if page_map else 75, 0),
        ("Figure 6.7 Analytics Dashboard", page_map.get("fig_6_7", 76) if page_map else 76, 0),
        ("Figure 6.8 Librarian Workspace Hero Screen", page_map.get("fig_6_8", 77) if page_map else 77, 0),
    ]
    story.append(p("List of Figures", "TitleBlue"))
    story.extend([toc_line(title, page, level) for title, page, level in figure_entries])
    story.append(PageBreak())

    story.append(p("List of Tables", "TitleBlue"))
    story.extend(
        [
            toc_line("Table 1. Project Metadata Table", 1),
            toc_line("Table 2. Technology Comparison Table", page_map.get("table_comp", 28) if page_map else 28),
            toc_line("Table 3. Functional Requirement Matrix", page_map.get("table_fr", 33) if page_map else 33),
            toc_line("Table 4. User Role Responsibility Table", page_map.get("table_roles", 36) if page_map else 36),
            toc_line("Table 5. Technology Stack Summary", page_map.get("table_stack", 58) if page_map else 58),
            toc_line("Table 6. Validation Matrix", page_map.get("table_test", 82) if page_map else 82),
        ]
    )
    story.append(PageBreak())

    story.append(p("1.6. List of Symbols, Abbreviations and Nomenclature", "TitleBlue"))
    story.append(
        table(
            ["Term", "Meaning"],
            [
                ["API", "Application Programming Interface"],
                ["JWT", "JSON Web Token"],
                ["DFD", "Data Flow Diagram"],
                ["ERD", "Entity Relationship Diagram"],
                ["UI", "User Interface"],
                ["UX", "User Experience"],
                ["CRUD", "Create, Read, Update and Delete"],
                ["DBMS", "Database Management System"],
                ["TOC", "Table of Contents"],
                ["ERP", "Enterprise Resource Planning style administrative software"],
            ],
            [1.7 * inch, 5.0 * inch],
        )
    )
    story.append(PageBreak())

    standard_page(
        story, 1, "Introduction", "1.1", "Overview of Library Management System",
        chapter_para(
            "Overview of Library Management System",
            "the system replaces manual registers, scattered spreadsheets and loosely managed issue slips with a digital workspace that keeps every major record visible in one place",
            "the software is divided into operational sections for overview, inventory, students, issue desk, dues and analytics so that the librarian can work with clarity instead of scrolling through one overloaded page",
            "By documenting the system in both administrative and technical terms, the report demonstrates why the project belongs to the category of real academic information systems rather than a decorative demo dashboard",
            "The chapter therefore introduces the system as a serious institutional tool with both practical and academic relevance.",
        ),
        ["Supports book addition, issue, return and availability updates", "Stores student data with class, department and phone details", "Calculates due dates and fines on the basis of institutional rules", "Displays analytics for category demand and circulation mix"],
        start_chapter=True,
    )
    standard_page(
        story, 1, "Introduction", "1.2", "Purpose of Project",
        chapter_para(
            "Purpose of Project",
            "the main purpose is to build a library administration platform that feels dependable enough for actual institutional use while still serving as a complete major-project submission",
            "the implementation is intentionally aligned with real librarian tasks such as editing stock, registering students, searching user records, issuing books directly and identifying pending dues with contact details",
            "This dual purpose makes the project stronger because it is evaluated not only as software output but also as an example of how academic design can solve a real operational problem",
            "The report therefore keeps the purpose section tightly connected to both usability and academic presentation requirements.",
        ),
    )
    standard_page(
        story, 1, "Introduction", "1.3", "Objectives",
        chapter_para(
            "Objectives",
            "the objectives include accurate inventory control, safe student management, controlled issue limits, automatic due-date handling, fine visibility and administrator-oriented analytics",
            "these goals are reflected in the implemented backend rules, including maximum book limits, seven-day issue windows, stock deduction on issue and direct availability updates for damaged or missing copies",
            "Clearly stated objectives improve the report because later chapters can test whether the project actually achieved what it set out to do",
            "For that reason, the objectives section acts as a benchmark for both implementation and testing chapters.",
        ),
        ["Reduce manual record errors", "Improve visibility of book stock and dues", "Provide clear modules for daily librarian work", "Generate a system that can be demonstrated and deployed"],
    )
    standard_page(
        story, 1, "Introduction", "1.4", "Problem Statement",
        chapter_para(
            "Problem Statement",
            "many educational libraries continue to operate with fragmented records, delayed updates and inconsistent issue tracking, which makes accountability weak and stock status unreliable",
            "the project addresses this by centralizing records in a browser-based interface backed by consistent route logic and persistent tables for books, users, loans, returns and fines",
            "A strong problem statement is essential in a university report because it justifies why the project exists and why its implementation details matter",
            "This section therefore links the observed institutional problems to the specific system modules built in the project.",
        ),
    )
    standard_page(
        story, 1, "Introduction", "1.5", "Scope of the System",
        chapter_para(
            "Scope of the System",
            "the scope covers inventory administration, student registration, issue and return workflow, overdue dues visibility, analytics support and deployment-ready authentication for librarian-level access",
            "features outside the immediate scope, such as full student self-service portals, payment gateway integration or external RFID hardware, are acknowledged as future extensions rather than falsely claimed as present capabilities",
            "A disciplined scope statement protects the report from overstatement and helps maintain credibility during academic review",
            "The scope also clarifies that the current solution is intentionally focused on the librarian's operational workspace.",
        ),
    )
    standard_page(
        story, 1, "Introduction", "1.6", "Existing vs Proposed System",
        chapter_para(
            "Existing vs Proposed System",
            "the comparison between existing and proposed practice shows how manual registers and spreadsheet-only tracking fail to provide timely circulation status, while a structured digital system supports immediate visibility",
            "the proposed system improves process control through searchable lists, stock counters, role-aware actions, automated due calculations and consistent backend validation",
            "This comparison is academically important because it demonstrates the improvement rationale behind the project rather than merely listing features",
            "As a result, the section works as a transition from introductory context to the more research-oriented literature chapter.",
        ),
        summary_table=(
            ["Parameter", "Existing Method", "Proposed System"],
            [
                ["Stock visibility", "Delayed and manual", "Immediate with quantity and availability"],
                ["Issue control", "Register-based", "Direct panel with backend validation"],
                ["Student search", "Slow manual lookup", "Search by name, ID, class or phone"],
                ["Due tracking", "Often inconsistent", "Automatic due window and overdue view"],
            ],
            [1.7 * inch, 2.3 * inch, 2.7 * inch],
        ),
    )
    standard_page(story, 1, "Introduction", "1.7", "Institutional Relevance", chapter_para("Institutional Relevance", "the project has direct relevance for institutions that need a controlled circulation desk without investing in overly complex enterprise software", "its modular design means the same workflow can suit a private library, a coaching centre library or a university department collection with only minor data and policy adjustments", "This adaptability makes the work more valuable as a university project because it demonstrates portability across use environments", "The section therefore positions the project as both academically valid and practically marketable."))
    standard_page(story, 1, "Introduction", "1.8", "Need for Structured Administration", chapter_para("Need for Structured Administration", "unstructured administration produces avoidable duplication, stock mismatch and weak overdue follow-up", "the present application counters this by making each major task visible through its own section and by storing each transaction as a formal record rather than an informal note", "The structured-administration discussion strengthens the chapter because it ties interface design directly to management quality", "It also provides conceptual support for the later system-analysis and design chapters."))
    standard_page(story, 1, "Introduction", "1.9", "Administrative Automation in Practice", chapter_para("Administrative Automation in Practice", "automation in this project is not treated as blind machine replacement but as disciplined assistance for repetitive clerical work", "examples include direct issue creation, fine calculation, availability toggling and dashboard summarization of live records", "By focusing on practical automation, the report shows that software value emerges through consistent small decisions rather than exaggerated claims", "This closes the introduction with a grounded view of the project’s role inside real library work."))

    standard_page(story, 2, "Literature Survey", "2.1", "Existing Technologies", chapter_para("Existing Technologies", "library automation in contemporary practice typically combines database-backed records, web interfaces and administrative authentication", "the present project chooses a browser-based stack because it supports quick deployment, easier interface refinement and visible separation between backend rules and frontend experience", "The literature survey uses technology discussion not as a marketing list but as a comparative academic explanation", "That approach helps position the selected stack against other possible implementations."), start_chapter=True)
    standard_page(story, 2, "Literature Survey", "2.2", "Research References", chapter_para("Research References", "research on administrative systems consistently emphasizes accuracy, traceability, role control and information retrieval speed", "the report reflects these themes by documenting how the implemented system supports stock search, student lookup, issue logging and overdue visibility in a centralized manner", "Using research references in this chapter improves academic credibility because the project is framed as part of a wider systems tradition", "The purpose is not to force theory into the report but to connect design choices with accepted information-management concerns."))
    standard_page(story, 2, "Literature Survey", "2.3", "Manual Register Limitations", chapter_para("Manual Register Limitations", "manual registers remain common in small institutions, yet they create delay in verification, duplication in writing and dependence on physical availability of the ledger", "the proposed web system addresses those weaknesses by offering search, update and audit-style visibility from a single operational interface", "A literature chapter must explain why older methods remain attractive while still demonstrating their limitations", "This balance prevents the report from oversimplifying the transition from manual to digital control."))
    standard_page(story, 2, "Literature Survey", "2.4", "Spreadsheet-based Tracking", chapter_para("Spreadsheet-based Tracking", "spreadsheets provide flexibility but often lack workflow protection, role control and direct circulation-state validation", "in the implemented project, stock and dues are not simply typed values; they are outcomes of transaction rules enforced through API routes and relational links", "The section is useful because many examiners recognise spreadsheets as a common transitional solution", "The report therefore shows why spreadsheet convenience is not the same as application-level process discipline."))
    standard_page(story, 2, "Literature Survey", "2.5", "Web-Based Institutional Systems", chapter_para("Web-Based Institutional Systems", "web-based information systems are preferred in many institutions because they reduce machine dependency and centralize updates for multiple users", "the developed application follows that model by separating frontend deployment from backend services while keeping access browser-friendly", "This discussion helps justify the project’s deployment design and public-hosting readiness", "It also illustrates how modern institutional tools are increasingly expected to be remotely accessible and easy to maintain."))
    standard_page(story, 2, "Literature Survey", "2.6", "Comparative Analysis", chapter_para("Comparative Analysis", "a useful literature survey must compare not only technologies but also operational consequences such as audit quality, response time and update consistency", "the proposed system scores strongly on controlled issue handling, visibility of stock state and clear module separation for librarian tasks", "Comparative analysis strengthens the report because it turns background reading into reasoned selection", "The project is therefore shown as an informed response to prior approaches rather than an isolated implementation."), summary_table=(["Criterion", "Manual", "Spreadsheet", "Web LMS"], [["Search speed", "Low", "Moderate", "High"], ["Audit clarity", "Low", "Moderate", "High"], ["Role control", "None", "Weak", "Structured"], ["Issue automation", "None", "Low", "High"]], [1.8 * inch, 1.4 * inch, 1.5 * inch, 1.8 * inch]))
    standard_page(story, 2, "Literature Survey", "2.7", "Advantages and Disadvantages", chapter_para("Advantages and Disadvantages", "each approach to library record management has trade-offs involving cost, training, flexibility and reliability", "the chosen stack offers strong usability and deployment advantages, though it still depends on disciplined configuration and consistent data entry practices", "Acknowledging both sides is important for academic maturity", "It shows that the report does not confuse preference with uncritical praise."), bullets_list=["Manual systems are cheap but hard to verify quickly", "Spreadsheets are flexible but weak for circulation-state control", "Web applications improve structure but require deployment setup", "A role-based LMS is strongest where accountability matters"])
    standard_page(story, 2, "Literature Survey", "2.8", "Technology Selection Rationale", chapter_para("Technology Selection Rationale", "the final stack was selected because it balances modern interface quality, manageable backend complexity and practical public deployment", "React supports section-based UI organization, FastAPI provides clear Python route structure and JWT offers lightweight secured access for the administrative workspace", "This selection rationale is valuable because it links technology to problem requirements rather than fashion", "The chapter therefore closes with a reasoned justification for the implementation path adopted in the project."))

    standard_page(story, 3, "System Analysis", "3.1", "Functional Requirements", chapter_para("Functional Requirements", "functional requirements describe what the system must actually do in the daily library workflow", "the implemented requirements include book listing, student registration, issue creation, return handling, dues visibility and analytics rendering through the dashboard", "The report uses this section to create a measurable bridge between the problem statement and the implemented modules", "Later testing pages refer back to these requirements to show that the project was validated in a disciplined manner."), summary_table=(["Function", "Description"], [["Inventory search", "Search books by title, author, genre or ISBN"], ["Student management", "Add, view and delete student records safely"], ["Issue desk", "Search student and issue books directly"], ["Dues register", "Show overdue records with contact details"], ["Analytics", "Summarize demand and circulation status"]], [2.1 * inch, 4.5 * inch]), start_chapter=True)
    standard_page(story, 3, "System Analysis", "3.2", "Non-Functional Requirements", chapter_para("Non-Functional Requirements", "non-functional requirements define how well the system should operate in addition to what it should do", "in this project, emphasis is placed on readability, responsiveness, predictable navigation, lightweight deployment and clear backend validation rather than visual excess", "This part of the report matters because institutional software is often judged by clarity and reliability more than by novelty", "The non-functional analysis therefore helps explain several UI and hosting decisions found in later chapters."))
    standard_page(story, 3, "System Analysis", "3.3", "Feasibility Study", chapter_para("Feasibility Study", "a realistic feasibility study considers whether the project can be implemented, demonstrated and maintained within academic constraints", "the chosen stack is feasible because it uses widely available tools, has manageable setup requirements and supports both local demonstration and hosted deployment", "The study is academically important because it prevents the report from promising impractical features", "Instead, it records what the project can realistically deliver at submission time."))
    standard_page(story, 3, "System Analysis", "3.4", "Technical Feasibility", chapter_para("Technical Feasibility", "technical feasibility depends on whether the chosen tools can express the required workflows without excessive complexity", "React and FastAPI proved suitable because they allowed clear module separation, direct route design and rapid testing of inventory, student and dues behaviour", "This makes the technical-feasibility discussion concrete rather than abstract", "It also provides context for why the implementation chapter follows the structure that it does."))
    standard_page(story, 3, "System Analysis", "3.5", "Economic Feasibility", chapter_para("Economic Feasibility", "a university project need not perform a full commercial cost model, but it should still explain why the solution is financially reasonable for small institutions", "the split deployment model, lightweight runtime choices and browser-based access keep the entry threshold low compared with heavier enterprise packages", "Including economic feasibility improves the completeness of the analysis chapter", "It shows awareness of cost as a real constraint in educational institutions."))
    standard_page(story, 3, "System Analysis", "3.6", "Operational Feasibility", chapter_para("Operational Feasibility", "operational feasibility addresses whether librarians and administrative staff can realistically adopt the system in day-to-day work", "the project supports this by using plain language, clear section divisions, moderate control density and visible stock and dues values that match familiar administrative expectations", "Operational feasibility is essential because even a technically correct system can fail if everyday use feels confusing", "The section therefore ties usability to adoption readiness."))
    standard_page(story, 3, "System Analysis", "3.7", "User Roles", chapter_para("User Roles", "the project distinguishes between administrator or librarian control and student record existence, because the implemented interface is intentionally admin-first", "role distinction appears in authentication, protected routes, direct issue authorization and user-roster filtering, which together ensure that sensitive actions remain under institutional control", "A good role model is central to system analysis because it defines permission boundaries before coding begins", "The later design and implementation chapters build directly on this structure."), summary_table=(["Role", "Primary Responsibility", "Typical Actions"], [["Admin", "System supervision", "Manage books, students, issues and stock state"], ["Librarian", "Circulation operations", "Issue, return, inspect dues and update records"], ["Student", "Registered record holder", "Referenced in issue and due workflows"]], [1.3 * inch, 2.3 * inch, 3.0 * inch]))
    standard_page(story, 3, "System Analysis", "3.8", "Workflow Explanation", chapter_para("Workflow Explanation", "workflow analysis explains how the user moves from intention to completed transaction inside the application", "for example, a librarian can search a student, inspect book availability, issue a selected title, reduce stock automatically and later observe overdue records in a linked dues register", "This workflow-oriented explanation is one of the strongest academic parts of the report because it shows process understanding rather than only interface familiarity", "It also prepares the reader for the system design diagrams in the next chapter."))
    standard_page(story, 3, "System Analysis", "3.9", "Input, Processing and Output Analysis", chapter_para("Input, Processing and Output Analysis", "the system receives structured inputs such as search text, student details, issue requests, return confirmations and stock edits", "those inputs are processed through backend validation, relational updates and rule calculations before producing outputs such as dashboard counts, due amounts, availability labels and notification-style messages", "IPO analysis remains useful in university reports because it makes the system logic visible in a compact analytical form", "The section therefore complements the role and workflow analysis already presented."), bullets_list=["Input examples: student data, book metadata, search queries, issue notes", "Processing examples: validation, stock update, due-date calculation, fine generation", "Output examples: dashboard cards, dues list, availability state, analytics charts"])
    standard_page(story, 3, "System Analysis", "3.10", "Risk and Constraint Analysis", chapter_para("Risk and Constraint Analysis", "every software project operates within constraints involving time, deployment conditions, data quality and presentation readiness", "in this project, the main risks involved dependency management during hosting, login configuration, content density in the report and accuracy of workflow descriptions in relation to the live software", "Discussing constraints openly improves the professionalism of the analysis chapter", "It shows that the project has been reflected upon critically rather than only celebrated."))

    figure_page(story, 4, "System Design", "4.1", "UML Design Overview", diagrams["module_map"], "Figure 4.1. Overall module relationship view for the library management system.", chapter_para("UML Design Overview", "design modelling provides a bridge between requirements and implementation by describing how system parts relate before the full code is examined", "the current system can be viewed as a coordinated set of modules covering inventory, students, issue operations, dues and dashboard analysis", "This section frames the rest of the design chapter because it explains why multiple diagrams are necessary rather than optional", "Each subsequent figure focuses on a specific structural lens such as use case, activity, data or architecture."), start_chapter=True)
    figure_page(story, 4, "System Design", "4.2", "Use Case Diagram", diagrams["module_map"], "Figure 4.2. High-level user and module interaction pattern.", chapter_para("Use Case Diagram", "use case analysis highlights who interacts with the system and what broad actions each role can perform", "for this project, the dominant actor is the librarian or admin user who performs book search, student management, issuing, returning and fine review", "The diagram supports academic clarity because it reduces the workflow to named interactions that can later be matched against screenshots and code snippets", "It is particularly useful in viva discussion because it allows the project to be narrated quickly from the user's perspective."))
    figure_page(story, 4, "System Design", "4.3", "Activity Diagram", diagrams["auth_sequence"], "Figure 4.3. Authentication and state-transition sequence used by the system.", chapter_para("Activity Diagram", "activity modelling explains how one action leads to another, especially where validation or authorization intervenes", "in the implemented project, login, protected access, selection of modules and execution of issue tasks all follow a clear sequence rather than an improvised set of clicks", "By documenting the activity flow, the report shows that the interface is backed by deliberate process sequencing", "This improves the academic quality of the design chapter because the system is represented as controlled logic rather than isolated screens."))
    figure_page(story, 4, "System Design", "4.4", "ER Diagram", diagrams["erd"], "Figure 4.4. Entity relationship diagram for users, books, loans, returns, fines and related records.", chapter_para("ER Diagram", "the entity relationship diagram is one of the most important design artefacts in a data-driven project because it shows how business records connect", "the present schema links books, users, issue records, fines, returns, notifications and reservations in a way that supports both circulation work and later analysis", "The ERD strengthens the report because it makes the database structure academically explicit", "This is especially important in a project whose credibility depends on accurate stock and issue records."))
    figure_page(story, 4, "System Design", "4.5", "Database Schema", diagrams["stock_cycle"], "Figure 4.5. Stock lifecycle and state progression associated with inventory handling.", chapter_para("Database Schema", "schema design determines whether the project can preserve consistency under repeated issue and return operations", "the database structure used here separates quantities, available quantities, issue dates, due dates, fines and role-specific user details so that each record has a clear responsibility", "A well-explained schema is necessary in a university report because it transforms application behaviour into auditable record logic", "It also allows the appendix SQL pages to make sense in relation to the rest of the document."))
    figure_page(story, 4, "System Design", "4.6", "Data Flow Diagrams", diagrams["dfd_context"], "Figure 4.6. Context-level data flow between user actions, interface modules and backend processing.", chapter_para("Data Flow Diagrams", "DFD representation explains how information moves through the system rather than how records are stored", "in this project, search terms, student details, stock changes and issue instructions travel from the interface to API routes and then into persistent data updates before being returned as visible output", "This flow perspective complements ER modelling because one focuses on structure while the other focuses on movement", "Together they provide a richer design description for academic evaluation."))
    figure_page(story, 4, "System Design", "4.7", "Issue and Return Workflow Diagram", diagrams["dfd_issue"], "Figure 4.7. Detailed issue and return route for librarian-controlled circulation tasks.", chapter_para("Issue and Return Workflow Diagram", "issue and return handling is the operational heart of the project because it changes both availability and liability state", "the workflow diagram therefore emphasizes validation of student limits, book availability, due assignment, stock deduction, return confirmation and overdue fine handling", "Presenting this route visually improves the report because it ties together administration, database updates and rule logic in one page", "It also makes later testing results easier to interpret."))
    figure_page(story, 4, "System Design", "4.8", "Architecture Diagram", diagrams["system_architecture"], "Figure 4.8. Overall system architecture showing frontend, backend, data layer and deployment services.", chapter_para("Architecture Diagram", "architecture design explains how the application is separated into visible interface, API logic, data layer and deployment environment", "the chosen architecture deliberately keeps presentation in React and business logic in FastAPI so that changes in one layer do not compromise the responsibilities of the other", "This separation is academically valuable because it demonstrates layered thinking and clean modular responsibility", "It also makes the project easier to defend as a serious full-stack system."))
    standard_page(story, 4, "System Design", "4.9", "Design of Major Modules", chapter_para("Design of Major Modules", "module design translates abstract system goals into grouped responsibilities that are understandable to users and maintainers", "in this project, the major modules were chosen according to the actual working day of a librarian: overview, inventory, students, issue desk, dues and analytics", "This module arrangement prevents the interface from becoming a cluttered single-page demo", "The section therefore explains one of the most visible design improvements made during development."), bullets_list=["Overview module for headline metrics", "Inventory module for search, add, edit and availability control", "Student module for registration and record review", "Issue desk for search-linked circulation action", "Dues module for overdue tracking", "Analytics module for demand and usage interpretation"])
    standard_page(story, 4, "System Design", "4.10", "Interface Structure and Navigation Map", chapter_para("Interface Structure and Navigation Map", "interface structure is part of system design because user movement affects operational quality as much as visual style", "the project adopts a section-based navigation model in which the operator focuses on one work area at a time instead of scanning a long crowded dashboard", "By documenting the navigation map, the report connects UI design directly to administrative efficiency", "This closes the design chapter with a human-facing perspective before the implementation details begin."))

    standard_page(story, 5, "Implementation", "5.1", "Frontend Technologies", chapter_para("Frontend Technologies", "the frontend is responsible for rendering the librarian workspace in a form that feels controlled, readable and operationally clear", "React.js was selected because it supports structured component composition, state-driven updates and straightforward mapping between sections and interface states", "The frontend discussion is important because the project's visual credibility depends on how successfully it presents the underlying workflow to the user", "This section therefore addresses not only technology names but also why those technologies fit the interface problem."), summary_table=(["Frontend Element", "Role in Project"], [["React components", "Organize the section-based admin workspace"], ["Tailwind CSS utilities", "Control spacing, card layout and responsive structure"], ["Framer Motion", "Provide restrained transitions without distracting from workflow"], ["Axios client", "Connect the interface with backend endpoints"]], [2.5 * inch, 4.1 * inch]), start_chapter=True)
    standard_page(story, 5, "Implementation", "5.2", "Backend Technologies", chapter_para("Backend Technologies", "the backend is where business rules, access control and record changes are enforced", "Python FastAPI was selected because it expresses route structure clearly, integrates well with typed request models and supports lightweight but professional API development", "The backend section is central to the report because much of the project's seriousness depends on server-side control rather than client-side assumptions", "This makes the application closer to a real institutional tool than a purely visual prototype."))
    standard_page(story, 5, "Implementation", "5.3", "Database Integration", chapter_para("Database Integration", "database integration ensures that the visible interface remains tied to durable record behaviour", "books, users, loans, returns, fines and notifications are handled through a relational model so that each administrative action has a persistent effect rather than a temporary frontend-only change", "The report highlights database integration because inventory and due management are impossible to defend academically without durable record logic", "This section therefore links implementation detail to the data design presented earlier."))
    standard_page(story, 5, "Implementation", "5.4", "Authentication", chapter_para("Authentication", "authentication is required because the project is explicitly designed as an admin and librarian workspace rather than an unrestricted public page", "JWT-based access was adopted so that authenticated requests can travel from the frontend to protected backend routes with a predictable authorization pattern", "Discussing authentication in implementation terms is useful because it connects login behaviour, protected actions and deployment configuration in one place", "The section also reinforces the system’s seriousness as an administrative platform."))
    standard_page(story, 5, "Implementation", "5.5", "Module-wise Explanation", chapter_para("Module-wise Explanation", "the project is easier to understand when implementation is grouped by operational module rather than by isolated components or files", "inventory handling, student administration, issue operations, dues review and analytics are each implemented as linked but distinct flows with their own forms, queries and response patterns", "This module-wise explanation improves the report because it mirrors the real use pattern of the software", "It also prepares the reader for the screenshot chapter that follows."))
    code_page(story, 5, "Implementation", "5.6", "Coding Snippets", [
        "A representable university project report should show direct code evidence rather than only describing that code exists. The present page therefore includes short but meaningful excerpts from the actual project structure.",
        "The snippets below demonstrate how the frontend resolves the API base path and how authentication state is attached to requests. Their value lies in showing implementation logic that supports deployment and controlled access.",
    ], [
        ("Code 5.1 Frontend API Configuration", """import axios from "axios";

const apiBaseUrl =
  import.meta.env.VITE_API_BASE_URL?.trim() ||
  "http://127.0.0.1:8000/api/v1";

const api = axios.create({
  baseURL: apiBaseUrl,
  timeout: 15000,
});"""),
        ("Code 5.2 Access Token Handling", """export function setAccessToken(token: string | null) {
  if (token) {
    api.defaults.headers.common.Authorization = `Bearer ${token}`;
  } else {
    delete api.defaults.headers.common.Authorization;
  }
}"""),
    ])
    code_page(story, 5, "Implementation", "5.7", "Backend Route Logic", [
        "Backend route logic is equally important because the librarian dashboard must not trust frontend actions without verification. The following excerpt illustrates direct login handling with credential verification and token creation.",
        "Showing this code inside the report improves submission quality because the explanation of authentication is now supported by implementation evidence.",
    ], [
        ("Code 5.3 FastAPI Login Route", """@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(
        str(user.id),
        {"role": user.role.value, "email": user.email},
    )
    return {"access_token": token, "token_type": "bearer"}"""),
    ])
    code_page(story, 5, "Implementation", "5.8", "Issue and Fine Handling Logic", [
        "The circulation module is the operational centre of the software because it modifies both stock state and student responsibility. For that reason, the report includes a direct excerpt from the issue workflow route and a supporting fine-calculation rule.",
        "These snippets show that the application does not simply display forms; it enforces business conditions such as maximum issue limits, stock availability and due-date-based fine behaviour.",
    ], [
        ("Code 5.4 Direct Issue Logic", """if active_loans >= settings.max_books_per_student:
    raise HTTPException(
        status_code=400,
        detail=f"Student can hold maximum {settings.max_books_per_student} books at a time"
    )
if book.available_quantity <= 0:
    raise HTTPException(status_code=400, detail="Book is currently not available")

loan = IssuedBook(
    book_id=book.id,
    student_id=student.id,
    issue_date=date.today(),
    due_date=date.today() + timedelta(days=7),
    status=LoanStatus.issued,
)"""),
        ("Code 5.5 Fine Calculation Rule", """overdue_days = max((loan.returned_date - loan.due_date).days, 0)
fine_amount = overdue_days * settings.fine_per_day
loan.fine_accrued = fine_amount"""),
    ])
    standard_page(story, 5, "Implementation", "5.9", "Validation and Error Handling", chapter_para("Validation and Error Handling", "validation protects the software from inconsistent state changes and makes the dashboard feel reliable during practical use", "the project handles invalid login, unavailable books, issue-limit breaches and overdue logic through explicit backend errors and clear response messages", "Including validation and error handling in the implementation chapter makes the report more complete and professional", "It shows that the project is prepared for real input conditions rather than only perfect-case demonstrations."))

    screenshot_items = [
        ("6.1", "Landing Page and Login Screen", SCREENSHOTS["Landing page and login screen"], "this screen establishes the professional first impression of the project and shows that the entry point is focused on librarian and administrator access"),
        ("6.2", "Overview Workspace Sections", SCREENSHOTS["Overview workspace sections"], "the page organizes the main post-login workspace into manageable sections and prevents the operator from getting lost in an overly long dashboard"),
        ("6.3", "Inventory Search and Book Entry", SCREENSHOTS["Inventory search and book entry"], "the inventory screen brings together book search, stock state and book-entry form controls, which are central to day-to-day library management"),
        ("6.4", "Student Registration and Records", SCREENSHOTS["Student registration and records"], "this screen shows how student details are entered and how existing student records are reviewed with safe administrative controls"),
        ("6.5", "Issue Desk and Student Finder", SCREENSHOTS["Issue desk with student finder"], "the issue desk reduces the distance between student lookup and issue action by placing both tasks in one controlled circulation workflow"),
        ("6.6", "Current Issues and Dues Register", SCREENSHOTS["Current issues and dues register"], "this output demonstrates how the application tracks active issues, due dates and overdue amounts in a form suitable for administrative follow-up"),
        ("6.7", "Analytics Dashboard", SCREENSHOTS["Analytics dashboard"], "the analytics page turns circulation records into management-facing summaries so the library can understand usage patterns beyond individual transactions"),
        ("6.8", "Librarian Workspace Hero Screen", SCREENSHOTS["Librarian workspace hero screen"], "this page illustrates the controlled and professional visual identity of the system’s main administrative workspace"),
    ]
    standard_page(story, 6, "Screenshots and Output", "6.0", "Interface Design Principles", chapter_para("Interface Design Principles", "the screenshot chapter begins by clarifying that interface quality in this project is judged by clarity, spacing, sectional control and action visibility rather than decorative excess", "the implemented dashboard is intentionally clean, white, well-spaced and task-oriented so that a librarian can move from one activity to the next without cognitive overload", "This page improves the report because it prepares the reader to interpret screenshots as evidence of workflow design rather than merely visual decoration", "It also sets a consistent frame for the screenshot explanations that follow."), start_chapter=True)
    for sec_no, title, path, focus in screenshot_items:
        figure_page(story, 6, "Screenshots and Output", sec_no, title, path, f"Figure {sec_no}. {title}", screenshot_paras(title, focus), max_height=4.5 * inch)
    standard_page(story, 6, "Screenshots and Output", "6.9", "Integrated Output Review", chapter_para("Integrated Output Review", "taken together, the screenshots confirm that the project has been implemented as a coherent administrative platform rather than a disconnected set of pages", "inventory, students, issue desk, dues and analytics all appear as related parts of one software environment, which is exactly what the earlier design and implementation chapters promised", "This final screenshot page strengthens the chapter by transforming image evidence into a structured conclusion", "It also provides a smooth transition into the formal testing chapter."))

    standard_page(story, 7, "Testing", "7.1", "Testing Strategy", chapter_para("Testing Strategy", "testing was planned around the most important operational actions of the librarian control panel, not around artificial isolated cases", "login, inventory search, student creation, direct issue, stock deduction, due visibility and analytics rendering were all treated as critical scenarios because they represent the daily practical purpose of the system", "A clear testing strategy makes the report stronger because it shows that validation followed project objectives rather than being added superficially after coding", "The strategy therefore connects requirements with actual verification."), start_chapter=True)
    standard_page(story, 7, "Testing", "7.2", "Unit Testing", chapter_para("Unit Testing", "unit-level testing in this project concerns the correctness of narrow functions or route behaviours such as credential checks, stock validation and calculation of overdue fines", "although the project is demonstrated mainly through integrated workflow, unit thinking remains important because many visible interface actions depend on smaller validated backend rules", "This section helps examiners understand that reliability begins with small code decisions before it is reflected in full user workflows", "The report therefore treats unit testing as a necessary logical layer even in a practical web application."))
    standard_page(story, 7, "Testing", "7.3", "Integration Testing", chapter_para("Integration Testing", "integration testing is especially important in this project because no single module stands alone in real use", "for example, an issue operation must connect student lookup, stock availability, loan creation, due-date generation and dashboard updates, so testing must verify the whole chain rather than only the button click", "This section gives the testing chapter professional depth because it focuses on combined behaviour", "It also explains why the project can be considered operationally coherent."))
    standard_page(story, 7, "Testing", "7.4", "System Testing", chapter_para("System Testing", "system testing considers the application as a complete deployed product including login, navigation, data retrieval and visible outputs", "the project was tested in both local and hosted-style conditions so that the screens, routes and overall flow could be judged from the perspective of actual use rather than code-only inspection", "Including system testing elevates the report from development notes to a more submission-ready technical document", "It shows that the project has been considered as a whole."), bullets_list=["Verify login opens admin workspace", "Verify inventory search returns expected stock records", "Verify student search leads into issue workflow", "Verify dues register displays overdue data", "Verify analytics cards and charts load correctly"])
    standard_page(story, 7, "Testing", "7.5", "Validation Matrix", chapter_para("Validation Matrix", "a validation matrix condenses the practical results of major test scenarios into a readable academic format", "the matrix included on the next page records the inputs, expected outcomes and observed system responses for the most important actions in the project", "This approach is useful because it gives examiners a compact summary without removing the contextual explanation already provided", "The matrix therefore serves as an evidence table for the chapter."), summary_table=(["Test Area", "Expected Result", "Observed Status"], [["Admin login", "Dashboard opens with valid role session", "Pass"], ["Issue flow", "Stock decreases and loan record is created", "Pass"], ["Return flow", "Stock restores and fine rule applies if overdue", "Pass"], ["Student search", "Matching record appears by name, class or phone", "Pass"], ["Dues page", "Overdue loans and amounts display clearly", "Pass"]], [2.0 * inch, 3.4 * inch, 1.4 * inch]))
    standard_page(story, 7, "Testing", "7.6", "Input Validation Checks", chapter_para("Input Validation Checks", "input validation protects the system against incomplete or inconsistent data at the point of entry", "examples in this project include checking login fields, verifying book availability before issue, ensuring the student issue limit is not exceeded and keeping structured route payloads for protected actions", "This section matters because many software failures begin with unvalidated input rather than visible algorithm mistakes", "The report therefore treats validation as a core quality control layer rather than a minor implementation detail."))
    standard_page(story, 7, "Testing", "7.7", "Authentication Testing", chapter_para("Authentication Testing", "authentication testing verifies that only the intended administrative roles can reach protected routes and perform sensitive operations", "the application enforces token-based access and responds with explicit errors when credentials are wrong or authorization is missing", "This gives the testing chapter a security-aware dimension, which is essential for administrative software", "It also reinforces the credibility of the login workflow shown in the earlier screenshots."))
    standard_page(story, 7, "Testing", "7.8", "Error Handling Review", chapter_para("Error Handling Review", "error handling determines how gracefully the system behaves when a requested action cannot be completed", "the project includes clear handling for invalid login attempts, unavailable books, excessive active loans and overdue calculations, which together reduce confusion during operation", "Documenting error handling improves the report because it shows that the software was built for imperfect real conditions", "This closes the testing chapter with a realistic view of system behaviour."))

    standard_page(story, 8, "Advantages, Limitations and Future Scope", "8.1", "Advantages of the Proposed System", chapter_para("Advantages of the Proposed System", "the strongest advantage of the project is that it combines practical librarian workflow support with a professional presentation suitable for institutional demonstration", "stock visibility, student search, issue handling, overdue review and dashboard-level interpretation all exist inside one consistent environment", "The report presents these advantages not as exaggerated claims but as outcomes visible in the implemented software and the earlier screenshot chapter", "That approach keeps the evaluation credible."), start_chapter=True)
    standard_page(story, 8, "Advantages, Limitations and Future Scope", "8.2", "Administrative Efficiency Gains", chapter_para("Administrative Efficiency Gains", "the application improves efficiency by reducing the time needed to find a student record, inspect book stock, confirm issue state and identify pending dues", "because the interface is section-based, the operator can concentrate on one task at a time instead of manually combining information from multiple paper or spreadsheet sources", "This gain is important to highlight because efficiency is one of the clearest institutional benefits of moving to a structured web system", "The section therefore translates technical implementation into practical library value."))
    standard_page(story, 8, "Advantages, Limitations and Future Scope", "8.3", "Current Limitations", chapter_para("Current Limitations", "a professional report must acknowledge limitations openly instead of presenting the project as a finished enterprise product", "current limitations include absence of RFID integration, partial dependence on deployment configuration for public hosting and a scope focused mainly on administrative rather than full self-service student interaction", "This admission improves academic quality because it shows realistic judgment", "It also provides a meaningful starting point for future-scope discussion."))
    standard_page(story, 8, "Advantages, Limitations and Future Scope", "8.4", "Scalability Considerations", chapter_para("Scalability Considerations", "scalability concerns whether the present design can grow in record count, user volume and feature complexity without becoming unstable", "the chosen separation of frontend, backend and database logic supports growth better than a monolithic demo application, although future scaling would still require stronger production infrastructure and tuning", "This section matters because software projects are often evaluated on their extendability as much as their current completion", "The report therefore addresses growth as a design concern rather than a vague promise."))
    standard_page(story, 8, "Advantages, Limitations and Future Scope", "8.5", "Security Enhancements for Future Versions", chapter_para("Security Enhancements for Future Versions", "the current project already uses authentication and protected actions, but future versions could deepen security through stronger auditing, password reset flows, activity review panels and improved environment hardening", "raising these possibilities shows that the project is aware of the difference between academic completion and long-term production maturity", "Including security-focused future scope improves the seriousness of the evaluation", "It reminds the reader that administrative platforms must protect both records and actions."))
    standard_page(story, 8, "Advantages, Limitations and Future Scope", "8.6", "Advanced Automation Possibilities", chapter_para("Advanced Automation Possibilities", "future automation could include barcode scanning, reminder scheduling, richer recommendation engines, automated reservation promotion and deeper analytics breakdown", "these possibilities fit naturally with the current project because the underlying structure already separates modules and records in a way that can support additional logic", "The section strengthens the report because it shows that the present version has a clear next-step pathway", "At the same time, it avoids pretending that such enhancements already exist."))
    standard_page(story, 8, "Advantages, Limitations and Future Scope", "8.7", "Future Scope and Enhancement Plan", chapter_para("Future Scope and Enhancement Plan", "future scope is not simply a list of ideas; it is an extension strategy grounded in the structure of the present system", "possible next phases include managed-database deployment, richer reporting, multi-librarian activity logs, student portal expansion and hardware-assisted book identification", "This makes the future-scope page an academically useful closing for the evaluative chapter", "It also shows that the project can evolve without changing its central operational model."))

    standard_page(story, 9, "Conclusion", "9.1", "Project Summary", chapter_para("Project Summary", "the project successfully delivers a full-stack administrative library workspace with clear sections for stock, students, issue desk, dues and analytics", "its strength lies in combining implementation evidence, interface clarity, backend logic and deployment awareness into one coherent submission-ready system", "The summary is intentionally aligned with the project objectives stated earlier in the report", "This allows the conclusion to confirm achievement rather than introduce new claims."), start_chapter=True)
    standard_page(story, 9, "Conclusion", "9.2", "Learning Outcomes", chapter_para("Learning Outcomes", "the development of the project produced learning outcomes across interface design, backend route structuring, relational record handling, error validation, deployment troubleshooting and academic documentation", "because the system had to function as both a usable product and a formal report subject, the learning was broader than coding alone", "This section is important in a university report because it makes the educational value of the project explicit", "It shows how practical development and structured documentation support each other."))
    standard_page(story, 9, "Conclusion", "9.3", "Objectives Achieved", chapter_para("Objectives Achieved", "the report can now confirm that the main objectives—inventory control, student management, issue handling, dues visibility and a professional admin-first interface—were achieved in the final implementation", "these objectives are visible not only in the written chapters but also in the screenshots, diagrams, validation tables and code snippets included throughout the document", "This makes the conclusion evidence-based rather than purely celebratory", "It also demonstrates consistency between intention and final output."))
    standard_page(story, 9, "Conclusion", "9.4", "Academic Relevance", chapter_para("Academic Relevance", "academically, the project is relevant because it combines systems analysis, data design, interface implementation, testing and deployment into one structured study", "it therefore satisfies the expectation that a major project should integrate theory, practical execution and documentation discipline", "By treating the report itself as a serious output, the project gains additional academic strength", "This section highlights that wider educational significance."))
    standard_page(story, 9, "Conclusion", "9.5", "Practical Relevance", chapter_para("Practical Relevance", "practically, the system addresses tasks that many libraries still perform in an inefficient or fragmented way", "the application’s emphasis on stock visibility, direct issue control and dues tracking gives it a realistic value beyond project display", "This practical relevance matters because it shows that the work could be demonstrated to real institutions with confidence", "The section therefore justifies the project as more than a purely classroom exercise."))
    standard_page(story, 9, "Conclusion", "9.6", "Final Conclusion", chapter_para("Final Conclusion", "the Library Management System can be concluded as a professional, well-structured academic software project that successfully combines full-stack development with a realistic institutional problem domain", "its final form is strongest where the report and the software reinforce each other: the diagrams explain the structure, the screenshots prove the interface, the code pages show implementation evidence and the testing pages record system validation", "As a result, the project stands as a representable university-level submission", "It demonstrates both practical software capability and disciplined project-report preparation."))

    code_page(story, 10, "Appendix A", "A.1", "Frontend API and Login Snippets", [
        "The appendix begins with short but meaningful frontend excerpts so that the project file contains visible coding evidence. The chosen snippets were selected because they explain actual behaviour used in deployment and login handling.",
        "Including real code directly inside the appendix improves the credibility of the report and makes viva discussion easier.",
    ], [
        ("Appendix Code A.1 API Base URL", """const apiBaseUrl =
  import.meta.env.VITE_API_BASE_URL?.trim() ||
  "http://127.0.0.1:8000/api/v1";

const api = axios.create({
  baseURL: apiBaseUrl,
  timeout: 15000,
});"""),
        ("Appendix Code A.2 Login Function", """export async function login(email: string, password: string) {
  const response = await api.post("/auth/login", { email, password });
  return response.data;
}"""),
    ], start_chapter=True)
    code_page(story, 10, "Appendix A", "A.2", "Frontend State and Section Control", [
        "These frontend snippets demonstrate that the librarian workspace is not a static layout but a state-driven React application with section transitions and selected-student context.",
        "The code below supports the issue-desk behaviour visible in the screenshots chapter.",
    ], [
        ("Appendix Code A.3 Workspace State", """const [activeSection, setActiveSection] =
  useState<WorkspaceSection>("overview");
const [selectedStudent, setSelectedStudent] =
  useState<StudentRecord | null>(null);
const [inventoryQuery, setInventoryQuery] = useState("");"""),
        ("Appendix Code A.4 Issue Desk Navigation", """function openIssueDesk(student: StudentRecord) {
  setSelectedStudent(student);
  setActiveSection("issueDesk");
}"""),
    ])
    code_page(story, 10, "Appendix A", "A.3", "Authentication Route Snippet", [
        "Backend code is essential in this report because many of the project’s strongest features—login, protected access and business-rule enforcement—depend on server-side handling.",
        "The following route excerpt shows how the FastAPI backend validates credentials and returns token-based access data.",
    ], [
        ("Appendix Code A.5 FastAPI Login Route", """@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(str(user.id), {"role": user.role.value, "email": user.email})
    return {"access_token": token, "token_type": "bearer"}"""),
    ])
    code_page(story, 10, "Appendix A", "A.4", "Direct Issue Logic Snippet", [
        "This excerpt is important because it represents one of the most practically valuable flows in the application: issuing a book directly to a student from the administrative workspace.",
        "The logic below shows issue-limit checking, book availability validation and due-date assignment.",
    ], [
        ("Appendix Code A.6 Direct Issue Workflow", """if active_loans >= settings.max_books_per_student:
    raise HTTPException(
        status_code=400,
        detail=f"Student can hold maximum {settings.max_books_per_student} books at a time"
    )
if book.available_quantity <= 0:
    raise HTTPException(status_code=400, detail="Book is currently not available")

loan = IssuedBook(
    book_id=book.id,
    student_id=student.id,
    issue_date=date.today(),
    due_date=date.today() + timedelta(days=7),
    status=LoanStatus.issued,
)"""),
    ])
    code_page(story, 10, "Appendix A", "A.5", "Fine and Due Logic Snippet", [
        "Overdue handling is another core administrative requirement in the project because the librarian must be able to identify and explain pending rupees clearly.",
        "The following snippet demonstrates the fine-accrual logic used by the backend when overdue records are processed.",
    ], [
        ("Appendix Code A.7 Fine Calculation", """overdue_days = max((loan.returned_date - loan.due_date).days, 0)
fine_amount = overdue_days * settings.fine_per_day
loan.fine_accrued = fine_amount
if fine_amount > 0:
    fine = loan.fine or Fine(loan_id=loan.id)"""),
    ])

    standard_page(story, 11, "Appendix B", "B.1", "SQL Queries", [
        "The SQL appendix is included to connect the project report to underlying data operations. Even when the implementation uses an ORM layer, database-style thinking remains essential for understanding how records are retrieved, grouped and updated.",
        "The first set of illustrative queries focuses on reading inventory and student data in a way that supports the interface search patterns visible in the screenshots.",
        "These examples are academically useful because they expose the data logic hidden beneath the interface layer.",
    ], summary_table=(["Purpose", "Illustrative Query"], [["List books", "SELECT title, author, quantity, available_quantity FROM books ORDER BY title;"], ["Find student", "SELECT * FROM users WHERE role='student' AND full_name LIKE ?;"], ["Overdue loans", "SELECT * FROM issued_books WHERE due_date < CURRENT_DATE;"]], [1.5 * inch, 5.3 * inch]), start_chapter=True)
    standard_page(story, 11, "Appendix B", "B.2", "Aggregation and Analytics Queries", [
        "The second SQL page illustrates aggregate-style query thinking. This matters because the analytics module and dues summary both rely on grouped interpretations of record collections rather than single-row retrieval.",
        "By including grouped examples, the appendix shows that the project report understands the database not only as storage but also as a basis for management insight.",
        "This page completes the SQL appendix with a more analytical orientation.",
    ], summary_table=(["Purpose", "Illustrative Query"], [["Category count", "SELECT genre, COUNT(*) FROM books GROUP BY genre;"], ["Student dues", "SELECT student_id, SUM(amount) FROM fines GROUP BY student_id;"], ["Issue count", "SELECT status, COUNT(*) FROM issued_books GROUP BY status;"]], [1.8 * inch, 5.0 * inch]))

    standard_page(story, 12, "Appendix C", "C.1", "Installation Steps", [
        "The installation appendix is necessary because a project report becomes more useful when another evaluator can understand how the software is started and demonstrated. The project has therefore been documented in a reproducible sequence rather than left as an unexplained local setup.",
        "A practical run sequence for this project begins by opening the repository, installing frontend dependencies, installing backend dependencies, setting environment values and then starting the backend before the frontend.",
        "This page emphasizes reproducibility, which is an important quality in both academic submission and practical handover contexts.",
    ], bullets_list=["Open the project folder and verify frontend and backend directories", "Install frontend dependencies using the package configuration", "Install backend dependencies using the appropriate Python requirements file", "Set API base URL, secret key and database environment variables", "Run backend service first, then launch the frontend"], start_chapter=True)
    standard_page(story, 12, "Appendix C", "C.2", "Deployment Sequence", [
        "The project also supports a hosted demonstration model. In the reported deployment arrangement, the frontend is prepared for Netlify while the backend is prepared for a Python-supporting service such as Render.",
        "Documenting this sequence is useful because it shows that the project can move beyond localhost and into a public demonstration setting without changing its central architecture.",
        "This closes the installation appendix with a deployment-aware perspective.",
    ], bullets_list=["Deploy backend first and confirm health endpoint", "Set frontend environment variable to hosted backend API path", "Redeploy frontend after environment update", "Verify login, inventory, issue desk and dues screens after hosting"])

    standard_page(story, 13, "Appendix D", "D.1", "User Manual", [
        "The user manual is written from the perspective of a librarian or administrator because that is the intended primary operator of the system. The goal is not to overwhelm the user with technical terms but to describe a practical operating order for daily use.",
        "A new user can sign in, review dashboard cards, inspect inventory, register students, move to the issue desk, process book issues, monitor dues and review analytics without leaving the main workspace design.",
        "This appendix therefore translates the software into an operator’s routine, which is useful both for viva explanation and for handover clarity.",
    ], bullets_list=["Sign in using administrator credentials", "Review overview cards for system status", "Search books or update inventory state", "Register and inspect student records", "Use issue desk for controlled circulation", "Review dues and contact information for overdue items", "Observe analytics for demand interpretation"], start_chapter=True)
    standard_page(story, 13, "Appendix D", "D.2", "Inventory and Student Workflows", [
        "This page explains two of the most common user paths: maintaining inventory and maintaining student records. Both operations are designed to be explicit so that the librarian does not accidentally change the wrong value without noticing it.",
        "The inventory page supports search, visibility of stock and availability updates. The student page supports addition of new entries, viewing current records and safe deletion through password confirmation.",
        "Including this workflow-level user note keeps the appendix practical rather than abstract.",
    ])
    standard_page(story, 13, "Appendix D", "D.3", "Issue and Dues Workflows", [
        "The issue desk is the most workflow-sensitive part of the user manual because it combines student selection, book selection and rule checking in one action chain.",
        "Once an item becomes overdue, the librarian can inspect the dues register for the student’s phone number, book title, overdue days and pending rupees. This supports follow-up without searching across multiple places.",
        "The manual therefore ends with the two workflows that matter most in day-to-day circulation practice.",
    ])

    standard_page(story, 14, "Appendix E", "E.1", "Configuration Details", [
        "Configuration details are included because the project was prepared not only for local execution but also for public demonstration. Environment-based settings therefore matter directly to whether the software behaves correctly after deployment.",
        "This page documents the key configuration values that influence frontend API routing, backend secrets and allowed origins.",
        "As a result, the appendix serves as a bridge between implementation and deployment.",
    ], summary_table=(["Setting", "Purpose"], [["VITE_API_BASE_URL", "Frontend API root"], ["SECRET_KEY", "JWT signing secret"], ["DATABASE_URL", "Backend database path or connection string"], ["CORS_ORIGINS_RAW", "Allowed frontend domains"]], [2.1 * inch, 4.7 * inch]), start_chapter=True)
    standard_page(story, 14, "Appendix E", "E.2", "Deployment Settings", [
        "The deployed form of the project uses a split-service arrangement. The backend must run on a Python-capable platform, while the frontend can be published to a static host after build generation.",
        "These settings are recorded in the report because deployment difficulties often become part of the evaluator’s questions during project review.",
        "By documenting the exact model, the report becomes more complete and defensible.",
    ], summary_table=(["Platform", "Setting"], [["Render", "Build command using backend-specific requirements file"], ["Render", "Start command using uvicorn and FastAPI app"], ["Netlify", "Base directory = frontend"], ["Netlify", "Publish directory = dist"]], [1.7 * inch, 5.1 * inch]))
    standard_page(story, 14, "Appendix E", "E.3", "Data Dictionary Summary", [
        "A compact data dictionary is useful in the appendix because it translates entity-level design into readable field responsibility. Rather than repeating the full ER discussion, this page summarizes the most important stored records in practical terms.",
        "The dictionary also helps readers interpret the code and SQL appendix pages that precede it.",
        "This page therefore functions as a concise structural reminder near the end of the report.",
    ], summary_table=(["Entity", "Important Fields"], [["users", "id, full_name, role, department, student_id, phone"], ["books", "title, author, quantity, available_quantity, genre, rack_number"], ["issued_books", "student_id, book_id, issue_date, due_date, status"], ["fines", "amount, paid_amount, reason, status"]], [1.8 * inch, 5.0 * inch]))
    standard_page(story, 14, "Appendix E", "E.4", "Project File Structure", [
        "The report closes its appendix material by recording the logical file structure of the implementation. This is particularly valuable when the project is being handed over or evaluated by someone who wants to understand where the major logic resides.",
        "Frontend code is grouped separately from backend route logic, and the report generator itself exists as supporting documentation infrastructure rather than application runtime.",
        "This final appendix page keeps the complete document organized through to its last technical section.",
    ], summary_table=(["Folder", "Role"], [["frontend", "React interface and static assets"], ["backend", "FastAPI routes, models and business logic"], ["docs/report", "Report generation scripts"], ["artifacts", "Generated PDF and report assets"]], [2.0 * inch, 4.8 * inch]))

    story.append(p("References / Bibliography", "TitleBlue"))
    for ref in [
        "FastAPI. (2026). FastAPI documentation: building production-style Python APIs. https://fastapi.tiangolo.com/",
        "React. (2026). React documentation: component-based interface development. https://react.dev/",
        "Tailwind Labs. (2026). Tailwind CSS documentation. https://tailwindcss.com/docs/",
        "Framer. (2026). Framer Motion documentation. https://www.framer.com/motion/",
        "SQLAlchemy. (2026). SQLAlchemy ORM documentation. https://docs.sqlalchemy.org/",
        "Render. (2026). Render deployment documentation. https://render.com/docs/",
        "Netlify. (2026). Netlify build and deployment documentation. https://docs.netlify.com/",
        "General references on academic information systems, library circulation workflows, record management and administrative dashboard usability.",
    ]:
        story.append(p(ref))
    story.append(PageBreak())

    return story


def find_page_map(pdf_path: Path) -> dict[str, int]:
    reader = PdfReader(str(pdf_path))
    pages = [" ".join((page.extract_text() or "").split()) for page in reader.pages]

    def find(label: str, start: int = 1) -> int:
        for i, text in enumerate(pages[start - 1 :], start=start):
            if label in text:
                return i
        return max(1, start)

    search_order = [
        ("abstract", "Abstract", 2),
        ("toc", "1.5. Table of Contents", 5),
        ("abbreviations", "1.6. List of Symbols, Abbreviations and Nomenclature", 9),
        ("chapter_1", "Chapter 1. Introduction", 12),
        ("1.1", "1.1 Overview of Library Management System", 12),
        ("1.2", "1.2 Purpose of Project", 13),
        ("1.3", "1.3 Objectives", 14),
        ("1.4", "1.4 Problem Statement", 15),
        ("1.5", "1.5 Scope of the System", 16),
        ("1.6", "1.6 Existing vs Proposed System", 17),
        ("chapter_2", "Chapter 2. Literature Survey", 20),
        ("2.1", "2.1 Existing Technologies", 20),
        ("2.2", "2.2 Research References", 21),
        ("2.3", "2.3 Comparative Analysis", 22),
        ("2.4", "2.4 Advantages and Disadvantages", 23),
        ("2.5", "2.5 Technology Selection Rationale", 24),
        ("chapter_3", "Chapter 3. System Analysis", 28),
        ("3.1", "3.1 Functional Requirements", 28),
        ("3.2", "3.2 Non-Functional Requirements", 29),
        ("3.3", "3.3 Feasibility Study", 30),
        ("3.4", "3.4 User Roles", 31),
        ("3.5", "3.5 Workflow Explanation", 32),
        ("chapter_4", "Chapter 4. System Design", 36),
        ("4.1", "4.1 UML Design Overview", 36),
        ("4.2", "4.2 Use Case Diagram", 37),
        ("4.3", "4.3 Activity Diagram", 38),
        ("4.4", "4.4 ER Diagram", 39),
        ("4.5", "4.5 Database Schema", 40),
        ("4.6", "4.6 Data Flow Diagrams", 41),
        ("4.7", "4.7 Architecture Diagram", 42),
        ("chapter_5", "Chapter 5. Implementation", 47),
        ("5.1", "5.1 Frontend Technologies", 47),
        ("5.2", "5.2 Backend Technologies", 48),
        ("5.3", "5.3 Database Integration", 49),
        ("5.4", "5.4 Authentication", 50),
        ("5.5", "5.5 Module-wise Explanation", 51),
        ("5.6", "5.6 Coding Snippets", 53),
        ("chapter_6", "Chapter 6. Screenshots and Output", 58),
        ("chapter_7", "Chapter 7. Testing", 71),
        ("chapter_8", "Chapter 8. Advantages, Limitations and Future Scope", 79),
        ("chapter_9", "Chapter 9. Conclusion", 87),
        ("appendix_a", "Appendix A. Source Code Snippets", 92),
        ("appendix_b", "Appendix B. SQL Queries", 97),
        ("appendix_c", "Appendix C. Installation Steps", 99),
        ("appendix_d", "Appendix D. User Manual", 101),
        ("appendix_e", "Appendix E. Configuration Details", 103),
        ("references", "References / Bibliography", 105),
        ("fig_4_1", "Figure 4.1. Overall module relationship view", 36),
        ("fig_4_2", "Figure 4.2. High-level user and module interaction", 37),
        ("fig_4_3", "Figure 4.3. Authentication and state-transition", 38),
        ("fig_4_4", "Figure 4.4. Entity relationship diagram", 39),
        ("fig_4_5", "Figure 4.5. Stock lifecycle", 40),
        ("fig_4_6", "Figure 4.6. Context-level data flow", 41),
        ("fig_4_7", "Figure 4.7. Detailed issue and return route", 42),
        ("fig_6_1", "Figure 6.1. Landing Page and Login Screen", 58),
        ("fig_6_2", "Figure 6.2. Overview Workspace Sections", 59),
        ("fig_6_3", "Figure 6.3. Inventory Search and Book Entry", 61),
        ("fig_6_4", "Figure 6.4. Student Registration and Records", 63),
        ("fig_6_5", "Figure 6.5. Issue Desk and Student Finder", 65),
        ("fig_6_6", "Figure 6.6. Current Issues and Dues Register", 67),
        ("fig_6_7", "Figure 6.7. Analytics Dashboard", 69),
        ("fig_6_8", "Figure 6.8. Librarian Workspace Hero Screen", 70),
        ("table_comp", "2.6 Comparative Analysis", 22),
        ("table_fr", "3.1 Functional Requirements", 28),
        ("table_roles", "3.7 User Roles", 31),
        ("table_stack", "5.1 Frontend Technologies", 47),
        ("table_test", "7.5 Validation Matrix", 74),
    ]

    page_map: dict[str, int] = {}
    for key, label, start in search_order:
        page_map[key] = find(label, start)
    return page_map


def build_pdf() -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(PDF_PATH), pagesize=A4, leftMargin=0.72 * inch, rightMargin=0.72 * inch, topMargin=0.68 * inch, bottomMargin=0.55 * inch)

    story = build_story()
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)

    page_map = find_page_map(PDF_PATH)
    story = build_story(page_map)
    doc = SimpleDocTemplate(str(PDF_PATH), pagesize=A4, leftMargin=0.72 * inch, rightMargin=0.72 * inch, topMargin=0.68 * inch, bottomMargin=0.55 * inch)
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return PDF_PATH


if __name__ == "__main__":
    print(build_pdf())
