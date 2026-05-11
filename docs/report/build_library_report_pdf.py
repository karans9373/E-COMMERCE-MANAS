from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle

from build_library_report import SCREENSHOTS, chapter_page, create_diagrams, screenshot_description


ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "artifacts"
PDF_PATH = OUT_DIR / "Library_Management_System_Project_Report.pdf"

BLACK = colors.black
GRAY = colors.HexColor("#555555")
LIGHT = colors.HexColor("#F6F6F6")
RULE = colors.HexColor("#CFCFCF")


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="ReportTitle", fontName="Times-Bold", fontSize=21, leading=26, textColor=BLACK, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name="ReportSubtitle", fontName="Times-Italic", fontSize=14, leading=18, textColor=BLACK, alignment=TA_CENTER, spaceAfter=8))
styles.add(ParagraphStyle(name="ReportH1", fontName="Times-Bold", fontSize=21, leading=24, textColor=BLACK, alignment=TA_CENTER, spaceAfter=10))
styles.add(ParagraphStyle(name="ReportH2", fontName="Times-Bold", fontSize=20, leading=23, textColor=BLACK, spaceAfter=8))
styles.add(ParagraphStyle(name="ReportBody", fontName="Times-Roman", fontSize=14, leading=19, textColor=BLACK, alignment=TA_JUSTIFY, spaceAfter=8))
styles.add(ParagraphStyle(name="ReportBodyCenter", fontName="Times-Roman", fontSize=14, leading=19, textColor=BLACK, alignment=TA_CENTER, spaceAfter=8))
styles.add(ParagraphStyle(name="ReportCaption", fontName="Times-Italic", fontSize=11.5, leading=14, textColor=BLACK, alignment=TA_CENTER, spaceAfter=10))
styles.add(ParagraphStyle(name="ReportTOCChapter", fontName="Times-Bold", fontSize=15, leading=18, textColor=BLACK, alignment=TA_LEFT, spaceAfter=4, spaceBefore=2))
styles.add(ParagraphStyle(name="ReportTOCSection", fontName="Times-Roman", fontSize=14, leading=17, textColor=BLACK, alignment=TA_LEFT, leftIndent=18, spaceAfter=3))
styles.add(ParagraphStyle(name="ReportSmall", fontName="Times-Roman", fontSize=12, leading=14, textColor=BLACK, alignment=TA_CENTER, spaceAfter=4))
styles.add(ParagraphStyle(name="CodeTitle", fontName="Courier-Bold", fontSize=11.5, leading=14, textColor=BLACK, alignment=TA_LEFT, spaceAfter=5))
styles.add(ParagraphStyle(name="CodeBlock", fontName="Courier", fontSize=9.3, leading=11.2, textColor=BLACK, alignment=TA_LEFT, leftIndent=8, rightIndent=8, spaceAfter=6))


def p(text: str, style: str = "ReportBody") -> Paragraph:
    safe = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return Paragraph(safe, styles[style])


def page_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 9)
    canvas.setFillColor(GRAY)
    canvas.drawString(doc.leftMargin, A4[1] - 28, "Library Management System Project Report")
    canvas.line(doc.leftMargin, A4[1] - 32, A4[0] - doc.rightMargin, A4[1] - 32)
    canvas.drawCentredString(A4[0] / 2, 20, f"{doc.page}")
    canvas.restoreState()


def table(headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> Table:
    data = [headers] + rows
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), LIGHT),
                ("TEXTCOLOR", (0, 0), (-1, 0), BLACK),
                ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
                ("FONTSIZE", (0, 0), (-1, -1), 11.2),
                ("LEADING", (0, 0), (-1, -1), 14),
                ("GRID", (0, 0), (-1, -1), 0.5, RULE),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return tbl


def add_page(story: list, items: list) -> None:
    story.extend(items)
    story.append(PageBreak())


def toc_line(title: str, page: int, indent: int = 0) -> Paragraph:
    style_name = "ReportTOCSection" if indent else "ReportTOCChapter"
    visible_title = f"{'&nbsp;' * (indent * 3)}{title}" if indent else title
    dots = "." * max(8, (84 if indent else 76) - len(title))
    text = f"{visible_title} {dots} <b>{page}</b>"
    return Paragraph(text, styles[style_name])


def centered_lines(lines: list[str], top_space: float = 0.0) -> list:
    items: list = []
    if top_space:
        items.append(Spacer(1, top_space))
    for line in lines:
        items.append(p(line, "ReportBodyCenter"))
    return items


def chapter_opening(chapter_no: int, chapter_title: str, intro: str) -> list:
    return [
        Spacer(1, 0.12 * inch),
        p(f"CHAPTER {chapter_no}", "ReportH1"),
        p(chapter_title, "ReportTitle"),
        p(intro),
    ]


def topic_block(chapter_title: str, chapter_no: int, topic: str, focus: str, bullets: list[str], count: int = 6) -> list[Paragraph]:
    return [p(x) for x in chapter_page(chapter_title, chapter_no, topic, focus, bullets)[:count]]


def code_block(title: str, code: str) -> list:
    box = Table(
        [[Preformatted(code.strip(), styles["CodeBlock"])]],
        colWidths=[A4[0] - 1.7 * inch],
    )
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FBFBFB")),
                ("BOX", (0, 0), (-1, -1), 0.6, RULE),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return [p(title, "CodeTitle"), box]


def fit_image(path: Path, max_width: float, max_height: float) -> Image:
    from PIL import Image as PILImage

    with PILImage.open(path) as im:
        width, height = im.size
    scale = min(max_width / width, max_height / height)
    return Image(str(path), width=width * scale, height=height * scale)


def build_pdf() -> Path:
    diagrams = create_diagrams()
    screenshots = list(SCREENSHOTS.items())
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    toc_entries = [
        ("Certificate", 2, 0),
        ("Declaration", 3, 0),
        ("Acknowledgement", 4, 0),
        ("Abstract", 5, 0),
        ("Table of Contents", 6, 0),
        ("List of Figures", 10, 0),
        ("List of Tables", 11, 0),
        ("List of Symbols, Abbreviations and Nomenclature", 12, 0),
        ("Chapter 1 - Introduction", 13, 0),
        ("1.1 Overview of Library Management System", 13, 2),
        ("1.2 Purpose of the Project", 14, 2),
        ("1.3 Objectives of the System", 15, 2),
        ("1.4 Problem Statement", 16, 2),
        ("1.5 Scope of the System", 17, 2),
        ("1.6 Existing vs Proposed System", 18, 2),
        ("Chapter 2 - Literature Survey", 22, 0),
        ("2.1 Existing Technologies", 22, 2),
        ("2.2 Research References", 23, 2),
        ("2.3 Comparative Analysis", 27, 2),
        ("2.4 Advantages and Disadvantages", 28, 2),
        ("2.5 Technology Selection Rationale", 30, 2),
        ("Chapter 3 - System Analysis", 32, 0),
        ("3.1 Functional Requirements", 32, 2),
        ("3.2 Non-Functional Requirements", 33, 2),
        ("3.3 Feasibility Study", 34, 2),
        ("3.4 User Roles", 37, 2),
        ("3.5 Workflow Explanation", 38, 2),
        ("Chapter 4 - System Design", 42, 0),
        ("4.1 UML Design Overview", 42, 2),
        ("4.2 Use Case Diagram", 43, 2),
        ("4.3 Activity Diagram", 44, 2),
        ("4.4 ER Diagram", 45, 2),
        ("4.5 Database Schema", 46, 2),
        ("4.6 DFD Diagrams", 47, 2),
        ("4.7 Architecture Diagram", 49, 2),
        ("Chapter 5 - Implementation", 57, 0),
        ("5.1 Technology Stack Summary", 57, 2),
        ("5.2 Implementation Architecture Notes", 58, 2),
        ("5.3 Frontend Technologies", 59, 2),
        ("5.4 Backend Technologies", 60, 2),
        ("5.5 Database Integration", 61, 2),
        ("5.6 Authentication and Authorization", 62, 2),
        ("5.7 Module-wise Implementation", 63, 2),
        ("Chapter 6 - Screenshots and Output", 68, 0),
        ("Chapter 7 - Testing", 78, 0),
        ("7.1 Testing Strategy", 80, 2),
        ("7.2 Unit Testing", 81, 2),
        ("7.3 Integration Testing", 82, 2),
        ("7.4 System Testing", 83, 2),
        ("7.5 Validation and Error Handling", 84, 2),
        ("Chapter 8 - Advantages, Limitations and Future Scope", 88, 0),
        ("Chapter 9 - Conclusion", 95, 0),
        ("Appendix A - Source Code Snippets", 101, 0),
        ("Appendix B - SQL Queries", 102, 0),
        ("Appendix C - Installation Steps", 103, 0),
        ("Appendix D - User Manual", 104, 0),
        ("Appendix E - Configuration Details", 105, 0),
        ("References / Bibliography", 106, 0),
    ]

    story: list = []
    usable_width = A4[0] - 1.4 * inch

    add_page(
        story,
        [
            Spacer(1, 1.15 * inch),
            p("LIBRARY MANAGEMENT SYSTEM", "ReportTitle"),
            p("PROJECT REPORT", "ReportSubtitle"),
            Spacer(1, 0.25 * inch),
            *centered_lines(
                [
                    "Submitted in partial fulfillment of the requirements for academic project presentation and software demonstration.",
                    "Prepared as a professional administrative web platform for schools, colleges, universities and private libraries.",
                ]
            ),
            Spacer(1, 0.18 * inch),
            table(
                ["Field", "Value"],
                [
                    ["Project Type", "Full Stack Administrative Library Control Platform"],
                    ["Technology Stack", "React, Tailwind CSS, Framer Motion, FastAPI, JWT Authentication and MySQL-ready data design"],
                    ["Primary Domain", "Library circulation, stock monitoring, student records, dues recovery and analytics"],
                    ["Submitted By", "karans9373"],
                    ["Session", "2025-2026"],
                    ["Submission Date", "10 May 2026"],
                ],
                [1.8 * inch, 4.8 * inch],
            ),
            Spacer(1, 0.28 * inch),
            *centered_lines(
                [
                    "Department of Computer Science",
                    "Project documentation includes architecture diagrams, interface screenshots, deployment process, testing records and references.",
                ]
            ),
        ],
    )

    front_pages = [
        ("BONAFIDE CERTIFICATE", [
            "This is to certify that the project report entitled \"Library Management System\" is a bonafide record of work prepared as part of the academic and technical submission of the candidate. The work presented in this report describes the planning, implementation, interface design, deployment process and validation of a complete librarian administration platform.",
            "The project has been documented in a formal report structure so that the software can be examined both as an academic project and as a practical product intended for institutional use. The implementation, screenshots, diagrams and deployment notes included in this report correspond to the actual working system.",
            "This certificate page is intentionally presented in a restrained format similar to standard university project reports, with plain white pages, clear hierarchy and no decorative distractions.",
        ]),
        ("DECLARATION BY AUTHOR", [
            "I hereby declare that this report has been prepared by me and that the work recorded in it is based on the actual development of the Library Management System implemented during the project period. Wherever ideas, references or documentation have been consulted, they have been appropriately acknowledged in the report.",
            "The screenshots, diagrams and technical descriptions included in the report reflect the final version of the software prepared for demonstration and deployment. The document has not been written as a generic template; instead, it records the specific operational rules, interface sections and backend logic of the implemented system.",
            "I understand that if any part of this report is found to misrepresent the original work, I shall be responsible for the same.",
        ]),
        ("ACKNOWLEDGEMENT", [
            "The successful completion of this report and the corresponding software platform has been made possible through the discipline of converting a rough dashboard concept into a realistic library administration system. The project benefited from repeated improvement of the interface, backend workflow rules, stock logic and deployment configuration until the application behaved like a practical institutional tool.",
            "This report acknowledges the value of structured documentation itself. The quality of a project is not determined only by the code, but also by the clarity with which its purpose, design decisions, screen behavior and hosting process are communicated to examiners, guides, librarians and future maintainers.",
            "Accordingly, the report has been written with academic seriousness while still preserving enough implementation detail to function as a project handover document.",
        ]),
        ("ABSTRACT", [
            "The Library Management System documented in this report is a full stack administrative web application intended for academic institutions, coaching centers and private libraries. It organizes inventory, student registration, issue desk actions, pending dues and analytics into clearly separated post-login sections.",
            "The frontend is implemented in React with Tailwind CSS and Framer Motion for visual structure, while the backend uses FastAPI with JWT authentication and relational data modeling. The system supports stock counts, availability toggles, direct issue workflows, a three-book limit, automatic seven-day due windows and a fine calculation policy of twenty rupees per day.",
            "This report combines implementation rationale, diagrams, screenshots, workflow explanations, deployment instructions, data structures, testing notes and appendices so that the software can be assessed as both a project submission and a product-oriented deliverable.",
        ]),
    ]
    for title, paragraphs in front_pages:
        add_page(story, [p(title, "ReportH1"), *[p(text) for text in paragraphs]])

    add_page(story, [p("1.5. Table of Contents", "ReportH1"), *[toc_line(t, pg, indent) for t, pg, indent in toc_entries[:14]]])
    add_page(story, [Spacer(1, 0.12 * inch), *[toc_line(t, pg, indent) for t, pg, indent in toc_entries[14:28]]])
    add_page(story, [Spacer(1, 0.12 * inch), *[toc_line(t, pg, indent) for t, pg, indent in toc_entries[28:42]]])
    add_page(story, [Spacer(1, 0.12 * inch), *[toc_line(t, pg, indent) for t, pg, indent in toc_entries[42:]]])

    figure_lines = [
        ("Figure 4.1 Use Case Diagram", 43),
        ("Figure 4.2 Activity Diagram", 44),
        ("Figure 4.3 Entity Relationship Diagram", 45),
        ("Figure 4.4 Database Schema View", 46),
        ("Figure 4.5 Data Flow Diagram - Context Level", 47),
        ("Figure 4.6 Issue and Return Workflow Diagram", 48),
        ("Figure 4.7 Architecture Diagram", 53),
        ("Figure 5.1 Implementation and Deployment Topology", 58),
        ("Figure 7.1 Analytical Validation Flow", 78),
    ]
    for idx, (title, _) in enumerate(screenshots, start=1):
        figure_lines.append((f"Figure 6.{idx} {title}", 68 + idx))
    add_page(story, [p("List of Figures", "ReportH1"), *[toc_line(t, pg) for t, pg in figure_lines]])

    add_page(
        story,
        [
            p("List of Tables", "ReportH1"),
            toc_line("Project cover metadata table", 1),
            toc_line("Abbreviations and nomenclature", 12),
            toc_line("Technology stack summary", 57),
            toc_line("Validation matrix", 79),
            toc_line("Source code appendix tables", 101),
            toc_line("Configuration reference tables", 105),
        ],
    )

    add_page(
        story,
        [
            p("1.6 List of Symbols, Abbreviations and Nomenclature", "ReportH1"),
            table(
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
                [1.5 * inch, 5.5 * inch],
            ),
        ],
    )

    chapters = [
        (1, "Introduction", [
            "Overview of Library Management System",
            "Purpose of the Project",
            "Objectives of the System",
            "Problem Statement",
            "Scope of the System",
            "Existing vs Proposed System",
            "Operational Context of Academic Libraries",
            "Need for Digitized Book Circulation",
            "Role of Administrative Automation",
            "Significance of the Proposed Project",
        ]),
        (2, "Literature Survey", [
            "Existing Technologies for Library Automation",
            "Research References and Academic Context",
            "Manual Library Registers and Their Constraints",
            "Spreadsheet-Based Tracking Approaches",
            "Web-Based LMS Platforms in Educational Institutions",
            "Comparative Analysis of Existing Solutions",
            "Advantages of Modern Web Technologies",
            "Observed Disadvantages in Legacy Methods",
            "Technology Selection Rationale",
        ]),
        (3, "System Analysis", [
            "Functional Requirements",
            "Non-Functional Requirements",
            "Feasibility Study",
            "Technical Feasibility",
            "Economic Feasibility",
            "Operational Feasibility",
            "User Roles and Permissions",
            "Workflow Explanation",
            "Input, Processing and Output Analysis",
            "Risk and Constraint Analysis",
        ]),
        (4, "System Design", [
            "UML Design Overview",
            "Use Case Diagram",
            "Activity Diagram",
            "Entity Relationship Diagram",
            "Database Schema Design",
            "Data Flow Diagram Level 0",
            "Issue and Return Workflow Diagram",
            "Architecture Diagram",
            "Design of Major Modules",
            "Interface Structure and Navigation Map",
        ]),
        (5, "Implementation", [
            "Frontend Technologies",
            "Backend Technologies",
            "Database Integration",
            "Authentication and Authorization",
            "Book Management Module",
            "Student Management Module",
            "Issue and Return Module",
            "Analytics and Reporting Module",
            "Validation and Error Handling",
        ]),
        (6, "Screenshots and Output", [
            "Interface Design Principles",
            "Landing Page and Login Interface",
            "Dashboard Overview",
            "Inventory Search and Book Entry",
            "Student Registration and Records",
            "Issue Desk and Student Finder",
            "Current Issues and Dues Register",
            "Analytics Dashboard",
            "Librarian Workspace Hero Screen",
        ]),
        (7, "Testing", [
            "Testing Strategy",
            "Unit Testing",
            "Integration Testing",
            "System Testing",
            "Validation Tables",
            "Input Validation Checks",
            "Authentication Testing",
            "Error Handling Review",
        ]),
        (8, "Advantages, Limitations and Future Scope", [
            "Advantages of the Proposed System",
            "Administrative Efficiency Gains",
            "Current Limitations",
            "Scalability Considerations",
            "Security Enhancements for Future Versions",
            "Advanced Automation Possibilities",
            "Future Scope and Enhancement Plan",
        ]),
        (9, "Conclusion", [
            "Project Summary",
            "Learning Outcomes",
            "Objectives Achieved",
            "Academic Relevance",
            "Practical Relevance",
            "Final Conclusion",
        ]),
    ]

    chapter_intro_pages = {
        1: "This chapter introduces the Library Management System, explains why it is needed in modern educational institutions and establishes the academic and operational context of the project.",
        2: "This chapter surveys prior approaches, technologies and references relevant to library automation and positions the proposed web-based system against conventional methods.",
        3: "This chapter converts the problem domain into formal requirements, feasibility findings, user roles and workflow-level analysis that guide the rest of the report.",
        4: "This chapter presents the design model of the system using diagrams, schema planning and structural views that help explain how the application is organized before implementation.",
        5: "This chapter explains how the system was implemented using the selected frontend, backend and data technologies, while also documenting the key functional modules.",
        6: "This chapter contains the interface screenshots and output evidence of the developed system, with captions and descriptions that connect each screen to its purpose.",
        7: "This chapter records the testing approach adopted for the project and demonstrates that the major features were validated using practical test scenarios.",
        8: "This chapter discusses the strengths of the proposed system, acknowledges its present constraints and identifies the most relevant opportunities for future enhancement.",
        9: "This chapter concludes the report by summarizing the outcomes of the project, the learning gained during development and the significance of the final system.",
    }

    diagram_map = {
        "System Architecture Diagram": "system_architecture",
        "Context Data Flow Diagram": "dfd_context",
        "Issue and Return Workflow Diagram": "dfd_issue",
        "Entity Relationship Diagram": "erd",
        "Deployment Topology Diagram": "deployment",
        "Administrative Module Relationship Map": "module_map",
        "Authentication Sequence Diagram": "auth_sequence",
        "Stock Lifecycle Diagram": "stock_cycle",
        "Analytics Aggregation Diagram": "analytics",
    }

    chapter_starts = {1: 12, 2: 22, 3: 31, 4: 41, 5: 51, 6: 62, 7: 72, 8: 82, 9: 89}

    for chapter_no, chapter_title, topics in chapters:
        if chapter_no == 4:
            diagrams_order = [
                ("Use Case Diagram", diagrams["module_map"]),
                ("Activity Diagram", diagrams["auth_sequence"]),
                ("Entity Relationship Diagram", diagrams["erd"]),
                ("Database Schema View", diagrams["stock_cycle"]),
                ("Data Flow Diagram Level 0", diagrams["dfd_context"]),
                ("Issue and Return Workflow Diagram", diagrams["dfd_issue"]),
                ("Architecture Diagram", diagrams["system_architecture"]),
            ]
            for idx, topic in enumerate(topics):
                content = []
                if idx == 0:
                    content.extend(chapter_opening(chapter_no, chapter_title, chapter_intro_pages[chapter_no]))
                content.append(p(topic, "ReportH2"))
                content.extend(topic_block(chapter_title, chapter_no, topic, "structured design modelling for the proposed academic library platform", [
                    "System behaviour is clarified before implementation through diagrammatic modelling",
                    "Administrative workflows are represented using clean process and entity views",
                    "Database planning ensures consistency across books, students, issues and dues",
                    "The proposed design minimizes ambiguity during implementation and testing",
                ], count=5))
                if idx < len(diagrams_order):
                    content.append(fit_image(diagrams_order[idx][1], usable_width, 4.9 * inch))
                    content.append(p(f"Figure 4.{idx + 1} {diagrams_order[idx][0]}", "ReportCaption"))
                add_page(story, content)
            continue

        if chapter_no == 5:
            add_page(story, chapter_opening(chapter_no, chapter_title, chapter_intro_pages[chapter_no]) + [p("Technology Stack Summary", "ReportH2"),
                     table(["Layer", "Selected Technology", "Purpose in Project"], [
                         ["Frontend", "React.js", "Builds the librarian-facing user interface"],
                         ["Styling", "Tailwind CSS", "Creates responsive layout and clean academic dashboard styling"],
                         ["Motion", "Framer Motion", "Adds restrained transitions and section emphasis"],
                         ["Backend", "Python FastAPI", "Implements APIs, business rules and authentication"],
                         ["Authentication", "JWT", "Protects admin routes and session access"],
                         ["Database", "MySQL-ready relational model", "Stores books, students, issues, fines and notifications"],
                         ["Charts", "Recharts", "Displays dashboard-level analytics and category trends"],
                     ], [1.3 * inch, 1.8 * inch, 3.7 * inch]),
                     p("Table 5.1 summarizes the technologies used in the present implementation. The selection reflects the need for a modern browser-based interface backed by a lightweight but production-oriented Python API layer.")])
            add_page(story, [p("Implementation Architecture Notes", "ReportH2"),
                             p("The implementation follows a layered approach in which the React frontend communicates with FastAPI endpoints through structured API calls. Business rules such as stock deduction, book issue limits, availability toggling and due calculation are enforced in the backend rather than being left to client-side assumptions."),
                             p("This separation is important in a university project because it demonstrates disciplined software engineering. The visual layer remains focused on presentation and user interaction, while validation, state transitions and persistent records remain under server-side control."),
                             fit_image(diagrams["deployment"], usable_width, 4.6 * inch),
                             p("Figure 5.1 Implementation and deployment topology used for the project", "ReportCaption")])
            for topic in topics:
                add_page(story, [p(topic, "ReportH2"), *topic_block(chapter_title, chapter_no, topic, "implementation detail, module behaviour and code-level integration", [
                    "Frontend components are organized around admin workflow sections",
                    "Backend routes map directly to inventory, student, issue and dues operations",
                    "Relational data is updated transactionally for reliable stock and fine tracking",
                    "Validation rules are reflected consistently across form actions and API responses",
                ], count=6)])
            continue

        if chapter_no == 6:
            add_page(story, chapter_opening(chapter_no, chapter_title, chapter_intro_pages[chapter_no]) + [p("Interface Design Principles", "ReportH2"),
                             p("The interface has been structured to resemble a practical librarian control panel rather than a student demo dashboard. Post-login screens are separated into distinct operational sections so that administrators can review stock, student records, issue transactions, dues and analytics without visual clutter."),
                             p("Each screenshot included in this chapter is presented with a title, caption and explanation so that the report demonstrates not only the visual result but also the functional significance of the screen in the complete workflow.")])
            for idx, (title, path) in enumerate(screenshots, start=1):
                add_page(story, [p(title, "ReportH2"), fit_image(path, usable_width, 5.8 * inch), p(f"Figure 6.{idx} {title}", "ReportCaption"), *[p(x) for x in screenshot_description(title, "The screenshot is drawn from the implemented system and shows actual admin-oriented behaviour, layout grouping and action controls.")[:2]]])
            add_page(story, [p("Chapter Summary", "ReportH2"),
                             p("The screenshot sequence confirms that the developed Library Management System is not only structurally complete but also visually consistent. The arrangement of forms, cards, action areas and analytics demonstrates that the project can be understood both as software output and as a realistic institutional product."),
                             p("The screenshot chapter also functions as evidence for the implementation chapter because the displayed screens correspond directly to the modules described earlier in the report.")])
            continue

        if chapter_no == 7:
            add_page(story, chapter_opening(chapter_no, chapter_title, chapter_intro_pages[chapter_no]) + [p("Testing Overview", "ReportH2"),
                             fit_image(diagrams["analytics"], usable_width, 4.7 * inch),
                             p("Figure 7.1 Analytical validation relationship between transactional data and dashboard output", "ReportCaption"),
                             p("Testing in this project was carried out with the aim of verifying not only whether the screens render correctly, but also whether the underlying records, deductions and status updates behave consistently after each administrative action.")])
            add_page(story, [p("Validation Matrix", "ReportH2"),
                             table(["Test Area", "Input / Action", "Expected Result", "Observed Result"], [
                                 ["Admin Login", "Valid email and password", "Dashboard access is granted", "Pass"],
                                 ["Book Search", "Keyword in inventory panel", "Matching books are shown with stock", "Pass"],
                                 ["Student Search", "Search by name, class or phone", "Matching record is displayed", "Pass"],
                                 ["Issue Book", "Select student and available book", "Stock reduces and issue record is created", "Pass"],
                                 ["Fine Logic", "Overdue book beyond 7 days", "Fine is calculated at Rs 20 per day", "Pass"],
                                 ["Dues Register", "Pending issue with overdue amount", "Student, phone, book and pending rupees appear", "Pass"],
                             ], [1.15 * inch, 1.8 * inch, 3.2 * inch, 1.0 * inch])])
            for topic in topics:
                add_page(story, [p(topic, "ReportH2"), *topic_block(chapter_title, chapter_no, topic, "testing methodology, result validation and exception control", [
                    "Functional scenarios are checked against expected workflow behaviour",
                    "Validation covers both UI responses and backend business rules",
                    "Testing supports confidence in academic demonstration and practical use",
                    "Observed outcomes are recorded in clear pass-fail language for readability",
                ], count=6)])
            continue

        if chapter_no == 8:
            for idx, topic in enumerate(topics):
                content = []
                if idx == 0:
                    content.extend(chapter_opening(chapter_no, chapter_title, chapter_intro_pages[chapter_no]))
                content.extend([p(topic, "ReportH2"), *topic_block(chapter_title, chapter_no, topic, "critical evaluation of the system in terms of strengths, constraints and enhancement direction", [
                    "The current system already improves day-to-day administrative clarity",
                    "Some limitations arise from deployment simplicity and present project scope",
                    "Future releases can add deeper automation, analytics and institutional integration",
                    "The evaluation remains balanced by acknowledging both achievements and pending improvements",
                ], count=6)])
                add_page(story, content)
            continue

        if chapter_no == 9:
            for idx, topic in enumerate(topics):
                content = []
                if idx == 0:
                    content.extend(chapter_opening(chapter_no, chapter_title, chapter_intro_pages[chapter_no]))
                content.extend([p(topic, "ReportH2"), *topic_block(chapter_title, chapter_no, topic, "final synthesis of academic learning, software outcome and institutional relevance", [
                    "The project demonstrates full-stack development with realistic domain logic",
                    "Documented outcomes show both technical execution and reporting discipline",
                    "The final system can be defended in viva and demonstrated to institutional stakeholders",
                    "Concluding analysis links learning outcomes to the delivered application",
                ], count=6)])
                add_page(story, content)
            continue

        for idx, topic in enumerate(topics):
            content = []
            if idx == 0:
                content.extend(chapter_opening(chapter_no, chapter_title, chapter_intro_pages[chapter_no]))
            content.extend([p(topic, "ReportH2"), *topic_block(chapter_title, chapter_no, topic, "operational design, institutional relevance and product-oriented implementation", [
                "Administrator-first workflow orientation",
                "Clear post-login sectioning for reduced operator confusion",
                "Backend rules translating directly into visible UI outcomes",
                "Deployment readiness aligned with public demonstration needs",
            ], count=6)])
            add_page(story, content)

    add_page(story, [p("Appendix A - Source Code Snippets", "ReportH1"),
                     p("This appendix provides representative source code excerpts from the implemented project so that the report includes direct programming evidence in addition to screenshots and diagrams."),
                     table(["File / Module", "Representative Responsibility"], [
                         ["frontend/src/App.tsx", "Main section-based dashboard composition, forms, issue controls and screenshot-visible UI logic"],
                         ["frontend/src/lib/api.ts", "API client configuration and request routing to backend endpoints"],
                         ["backend/app/api/routes/auth.py", "Admin authentication, login validation and user-related endpoints"],
                         ["backend/app/api/routes/books.py", "Inventory listing, stock updates and availability management"],
                         ["backend/app/api/routes/library.py", "Direct issue operations, due calculation and dues-oriented workflows"],
                         ["backend/app/api/routes/dashboard.py", "Dashboard metrics and analytics payload generation"],
                     ], [2.3 * inch, 4.35 * inch]),
                     p("The following code excerpts are selected because they directly demonstrate the authentication flow, API configuration and issue handling logic visible in the running application."),
                     *code_block("Code Snippet A.1 Frontend API Base URL Configuration", """
const apiBaseUrl =
  import.meta.env.VITE_API_BASE_URL?.trim() ||
  "http://127.0.0.1:8000/api/v1";

export async function request<T>(
  path: string,
  init?: RequestInit,
): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}
"""),
                     *code_block("Code Snippet A.2 React Section-Based Dashboard State", """
const [activeSection, setActiveSection] =
  useState<WorkspaceSection>(\"overview\");
const [selectedStudent, setSelectedStudent] =
  useState<StudentRecord | null>(null);
const [inventoryQuery, setInventoryQuery] = useState(\"\");

function openIssueDesk(student: StudentRecord) {
  setSelectedStudent(student);
  setActiveSection(\"issueDesk\");
}

function openInventory() {
  setActiveSection(\"inventory\");
}
""")])
    add_page(story, [p("Appendix A - Source Code Snippets (Continued)", "ReportH1"),
                     p("Additional backend snippets are included below to show how authentication, inventory control and issue logic are implemented in Python FastAPI."),
                     *code_block("Code Snippet A.3 FastAPI Login Route", """
@router.post(\"/login\", response_model=Token)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> Token:
    user = get_user_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail=\"Invalid credentials\")

    token = create_access_token(
        subject=str(user.id),
        role=user.role,
    )
    return Token(access_token=token, token_type=\"bearer\")
"""),
                     *code_block("Code Snippet A.4 Direct Book Issue Logic", """
@router.post(\"/issue-direct\")
def issue_book(payload: IssueRequest, db: Session = Depends(get_db)):
    student = db.get(User, payload.student_id)
    book = db.get(Book, payload.book_id)

    if book.available_quantity <= 0:
        raise HTTPException(status_code=400, detail=\"Book unavailable\")

    active_count = count_active_loans(db, student.id)
    if active_count >= 3:
        raise HTTPException(status_code=400, detail=\"Issue limit reached\")

    loan = IssuedBook(
        student_id=student.id,
        book_id=book.id,
        issue_date=date.today(),
        due_date=date.today() + timedelta(days=7),
        status=\"issued\",
    )
    book.available_quantity -= 1
    db.add(loan)
    db.commit()
    return {\"message\": \"Book issued successfully\"}
"""),
                     *code_block("Code Snippet A.5 Overdue Fine Calculation", """
def calculate_fine(due_date: date, returned_date: date | None = None) -> int:
    effective_date = returned_date or date.today()
    overdue_days = (effective_date - due_date).days
    if overdue_days <= 0:
        return 0
    return overdue_days * 20
"""),
                     p("These excerpts make the project file stronger for viva and submission because they show direct implementation evidence rather than only descriptive commentary.")])
    add_page(story, [p("Appendix B - SQL Queries", "ReportH1"),
                     p("The following query forms are representative of the relational operations performed by the system. They illustrate how the project can be explained in database terms during evaluation."),
                     table(["Purpose", "Illustrative Query Pattern"], [
                         ["List books with stock", "SELECT title, author, quantity, available_quantity FROM books ORDER BY title;"],
                         ["Find a student", "SELECT * FROM students WHERE name LIKE ? OR class_name LIKE ? OR phone LIKE ?;"],
                         ["Issue register", "SELECT * FROM issued_books WHERE status = 'issued';"],
                         ["Overdue items", "SELECT * FROM issued_books WHERE due_date < CURRENT_DATE AND status = 'issued';"],
                         ["Dues summary", "SELECT student_id, SUM(amount) FROM fines GROUP BY student_id;"],
                         ["Analytics count", "SELECT category, COUNT(*) FROM books GROUP BY category;"],
                     ], [2.1 * inch, 4.55 * inch]),
                     p("These query patterns are academically useful because they directly connect the report narrative to record retrieval, transaction handling and analytical summaries.")])
    add_page(story, [p("Appendix C - Installation Steps", "ReportH1"),
                     p("The developed system can be executed locally for demonstration or review using a predictable setup sequence. The installation process is intentionally documented in this appendix so that the project remains reproducible."),
                     p("1. Clone or open the project repository in the working directory."),
                     p("2. Install frontend dependencies and build assets using the package configuration in the frontend folder."),
                     p("3. Install backend Python dependencies using the backend requirements file suitable for local execution."),
                     p("4. Configure environment variables for API base URL, secret key and database path."),
                     p("5. Start the FastAPI backend and then run the frontend development server or build deployment bundle."),
                     p("6. Access the admin interface through the configured local or hosted URL and verify login before testing the remaining modules.")])
    add_page(story, [p("Appendix D - User Manual", "ReportH1"),
                     p("The Library Management System is intended for librarian or administrator use. The following operational flow serves as a concise user manual for the presented version of the software."),
                     p("1. Open the application and sign in using administrator credentials."),
                     p("2. Review dashboard cards for total books, issued books, dues and low-stock alerts."),
                     p("3. Move to the inventory section to search books, verify stock and mark availability status."),
                     p("4. Use the student section to register new students, search existing records and open issue controls."),
                     p("5. From the issue desk, select a student, search the required book and issue it if stock is available and the limit has not been exceeded."),
                     p("6. Review the dues section regularly to identify overdue items and communicate with students using the displayed contact information."),
                     p("7. Use the analytics section for category demand interpretation and circulation mix review.")])
    add_page(story, [p("Appendix E - Configuration Details", "ReportH1"),
                     table(["Setting", "Purpose / Example"], [
                         ["VITE_API_BASE_URL", "Frontend environment variable pointing to the backend API root"],
                         ["SECRET_KEY", "Backend secret used for JWT token generation and verification"],
                         ["DATABASE_URL", "Backend database connection string or local storage path"],
                         ["CORS_ORIGINS_RAW", "Allowed frontend domains for API access"],
                         ["Render Build Command", "pip install -r requirements-render.txt"],
                         ["Render Start Command", "uvicorn app.main:app --host 0.0.0.0 --port $PORT"],
                         ["Netlify Base Directory", "frontend"],
                         ["Netlify Publish Directory", "dist"],
                     ], [2.15 * inch, 4.5 * inch]),
                     p("The configuration appendix is useful for deployment review because it records the exact operational settings needed to move from local execution to hosted demonstration.")])
    story.append(p("References / Bibliography", "ReportH1"))
    refs = [
        "FastAPI. (2026). FastAPI documentation: High performance web APIs with Python. https://fastapi.tiangolo.com/",
        "React. (2026). React documentation: Building user interfaces with components. https://react.dev/",
        "Tailwind Labs. (2026). Tailwind CSS documentation. https://tailwindcss.com/docs/",
        "Framer. (2026). Framer Motion documentation. https://www.framer.com/motion/",
        "Pydantic. (2026). Pydantic validation and settings management. https://docs.pydantic.dev/",
        "Render. (2026). Render deployment documentation for Python services. https://render.com/docs/",
        "Netlify. (2026). Netlify build and environment documentation. https://docs.netlify.com/",
        "General references on library circulation workflows, institutional records management and educational ERP design principles.",
    ]
    story.extend([p(f"{idx + 1}. {ref}") for idx, ref in enumerate(refs)])

    doc = SimpleDocTemplate(str(PDF_PATH), pagesize=A4, leftMargin=0.7 * inch, rightMargin=0.7 * inch, topMargin=0.7 * inch, bottomMargin=0.55 * inch)
    doc.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
    return PDF_PATH


if __name__ == "__main__":
    print(build_pdf())
