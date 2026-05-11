import {
  AlertTriangle,
  ArrowLeft,
  BookCopy,
  BookOpenCheck,
  BookPlus,
  BookUp,
  ChartColumn,
  CreditCard,
  Home,
  IdCard,
  LibraryBig,
  LogOut,
  MoonStar,
  Printer,
  Search,
  Save,
  ShieldCheck,
  SunMedium,
  Trash2,
  UserPlus,
  Users,
} from "lucide-react";
import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import jsPDF from "jspdf";
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Badge, Button, Field, Panel, SectionHeading, StatCard } from "./components/ui";
import {
  createBook,
  createStudent,
  deleteStudent,
  fetchBooks,
  fetchCatalogMeta,
  fetchDues,
  fetchLoans,
  fetchOverview,
  fetchProfile,
  fetchUsers,
  issueBookToStudent,
  login,
  returnBook,
  setAccessToken,
  toggleBookAvailability,
  updateBook,
} from "./lib/api";
import { BookItem, CatalogMeta, DashboardOverview, DueItem, LibraryCard, LoanItem, SessionUser, UserRosterItem } from "./types";

type ThemeMode = "light" | "dark";
type WorkspaceSection = "overview" | "inventory" | "students" | "issue-desk" | "dues" | "analytics";
type WorkspaceView = "home" | WorkspaceSection;

const libraryVideo = "/media/library/custom-hero.mp4";
const emptyMeta: CatalogMeta = {
  genres: [],
  authors: [],
  categories: [],
  departments: [],
  courses: [],
};

const emptyBookForm = {
  title: "",
  subtitle: "",
  author: "",
  isbn: "",
  publisher: "",
  genre: "Science",
  rack_number: "SCI-1A-01",
  quantity: 5,
  available_quantity: 5,
  description: "",
  cover_image_url: "",
  language: "en",
  publication_year: new Date().getFullYear(),
  pages: 180,
  tags: "school, library",
  ai_summary: "",
  category_id: 0,
};

const workspaceSections: Array<{
  id: WorkspaceSection;
  label: string;
  icon: typeof LibraryBig;
  hint: string;
  title: string;
  subtitle: string;
}> = [
  {
    id: "overview",
    label: "Overview",
    icon: LibraryBig,
    hint: "Daily summary",
    title: "Overview dashboard",
    subtitle: "Operational summary, counts, and current library signals for the day.",
  },
  {
    id: "inventory",
    label: "Inventory",
    icon: BookCopy,
    hint: "Books and stock",
    title: "Inventory and stock control",
    subtitle: "Book search, stock editing, shelf management, and availability control in one place.",
  },
  {
    id: "students",
    label: "Students",
    icon: Users,
    hint: "Register and manage",
    title: "Student records and library cards",
    subtitle: "Register new students, review existing records, and manage printable library cards.",
  },
  {
    id: "issue-desk",
    label: "Issue Desk",
    icon: BookPlus,
    hint: "Search student and issue",
    title: "Issue desk and circulation",
    subtitle: "Search a student, inspect details, select a book, and complete the issue workflow.",
  },
  {
    id: "dues",
    label: "Dues",
    icon: CreditCard,
    hint: "Loans and fines",
    title: "Loans, returns, and dues",
    subtitle: "Monitor current issues, process returns, and track overdue fines with phone details.",
  },
  {
    id: "analytics",
    label: "Analytics",
    icon: ChartColumn,
    hint: "Usage and demand",
    title: "Analytics and demand",
    subtitle: "Category demand and circulation patterns for the librarian or administrator.",
  },
];

function getViewFromHash(): WorkspaceView {
  const value = window.location.hash.replace("#", "").trim();
  if (!value || value === "home") {
    return "home";
  }
  return workspaceSections.some((section) => section.id === value) ? (value as WorkspaceSection) : "home";
}

export default function App() {
  const [theme, setTheme] = useState<ThemeMode>("light");
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("library_token"));
  const [currentView, setCurrentView] = useState<WorkspaceView>(() => getViewFromHash());
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("Admin-first library panel for inventory, issue tracking, stock control, and dues management.");
  const [user, setUser] = useState<SessionUser | null>(null);
  const [overview, setOverview] = useState<DashboardOverview | null>(null);
  const [catalogMeta, setCatalogMeta] = useState<CatalogMeta>(emptyMeta);
  const [books, setBooks] = useState<BookItem[]>([]);
  const [students, setStudents] = useState<UserRosterItem[]>([]);
  const [loans, setLoans] = useState<LoanItem[]>([]);
  const [dues, setDues] = useState<DueItem[]>([]);
  const [selectedBookId, setSelectedBookId] = useState<number | null>(null);
  const [selectedStudentId, setSelectedStudentId] = useState<number | null>(null);
  const [searchQuery, setSearchQuery] = useState("science");
  const [studentSearch, setStudentSearch] = useState("");
  const [issueBookSearch, setIssueBookSearch] = useState("");
  const [loginForm, setLoginForm] = useState({
    email: "admin@aetherlibrary.com",
    password: "Admin@123",
  });
  const [studentForm, setStudentForm] = useState({
    full_name: "",
    department: "School Library",
    class_name: "Class 8",
    phone: "",
    email: "",
    avatar_url: "",
  });
  const [issueDrafts, setIssueDrafts] = useState<Record<number, { bookId: number; note: string }>>({});
  const [deletePasswordByStudent, setDeletePasswordByStudent] = useState<Record<number, string>>({});
  const [bookForm, setBookForm] = useState(emptyBookForm);
  const [cardPreviewStudent, setCardPreviewStudent] = useState<UserRosterItem | null>(null);
  const studentCardPanelRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    document.documentElement.dataset.theme = theme === "dark" ? "dark" : "light";
  }, [theme]);

  useEffect(() => {
    void loadMeta();
  }, []);

  useEffect(() => {
    const handleHashChange = () => setCurrentView(getViewFromHash());
    window.addEventListener("hashchange", handleHashChange);
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, []);

  useEffect(() => {
    setAccessToken(token);
    if (!token) {
      localStorage.removeItem("library_token");
      setUser(null);
      setOverview(null);
      setBooks([]);
      setStudents([]);
      setLoans([]);
      setDues([]);
      setSelectedStudentId(null);
      setCardPreviewStudent(null);
      if (window.location.hash) {
        window.location.hash = "";
      }
      setCurrentView("home");
      return;
    }
    localStorage.setItem("library_token", token);
    void bootstrap();
  }, [token]);

  const availableBooks = useMemo(() => books.filter((item) => item.available_quantity > 0), [books]);

  const filteredStudents = useMemo(() => {
    const query = studentSearch.trim().toLowerCase();
    if (!query) {
      return students;
    }
    return students.filter((student) =>
      [student.full_name, student.student_id || "", student.phone || "", student.department].some((value) => value.toLowerCase().includes(query)),
    );
  }, [studentSearch, students]);

  const selectedStudent =
    students.find((student) => student.id === selectedStudentId) ??
    filteredStudents.find((student) => student.id === selectedStudentId) ??
    filteredStudents[0] ??
    students[0] ??
    null;

  const issueDeskBooks = useMemo(() => {
    const query = issueBookSearch.trim().toLowerCase();
    const pool = query
      ? availableBooks.filter((book) =>
          [book.title, book.author, book.genre, book.isbn].some((value) => value.toLowerCase().includes(query)),
        )
      : availableBooks;
    return pool.slice(0, 12);
  }, [availableBooks, issueBookSearch]);

  useEffect(() => {
    if (!selectedStudentId && students.length > 0) {
      setSelectedStudentId(students[0].id);
    }
  }, [students, selectedStudentId]);

  async function loadMeta() {
    try {
      const meta = await fetchCatalogMeta();
      setCatalogMeta(meta);
      setBookForm((current) => ({
        ...current,
        genre: meta.genres[0] || current.genre,
        category_id: meta.categories[0]?.id || 0,
      }));
    } catch {
      setMessage("Could not load catalog metadata.");
    }
  }

  async function bootstrap(currentQuery = searchQuery) {
    setBusy(true);
    try {
      const [profile, dashboard, bookPayload, studentPayload, loanPayload, duePayload] = await Promise.all([
        fetchProfile(),
        fetchOverview(),
        fetchBooks(currentQuery),
        fetchUsers(),
        fetchLoans(),
        fetchDues(),
      ]);
      setUser({
        id: profile.id,
        email: profile.email,
        full_name: profile.full_name,
        role: profile.role,
        department: profile.department,
        student_id: profile.student_id,
        avatar_url: profile.avatar_url,
        preferred_language: profile.preferred_language,
      });
      setOverview(dashboard);
      setBooks(bookPayload.results);
      setStudents(studentPayload.items);
      setLoans(loanPayload.items);
      setDues(duePayload.items);
      setCardPreviewStudent((current) =>
        current ? studentPayload.items.find((student) => student.id === current.id) ?? current : null,
      );
    } catch (error) {
      setMessage(getErrorMessage(error));
      setToken(null);
    } finally {
      setBusy(false);
    }
  }

  function navigateTo(view: WorkspaceView) {
    setCurrentView(view);
    if (view === "home") {
      window.location.hash = "home";
    } else {
      window.location.hash = view;
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function handleLogin(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    try {
      const response = await login(loginForm.email, loginForm.password);
      if (response.user.role !== "admin" && response.user.role !== "librarian") {
        setMessage("This panel is only for librarian and admin access.");
        setBusy(false);
        return;
      }
      setToken(response.access_token);
      navigateTo("home");
      setMessage(`Welcome ${response.user.full_name}. Librarian workspace is ready.`);
    } catch (error) {
      setMessage(getErrorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  async function handleSearch(event?: FormEvent) {
    event?.preventDefault();
    try {
      const payload = await fetchBooks(searchQuery);
      setBooks(payload.results);
    } catch (error) {
      setMessage(getErrorMessage(error));
    }
  }

  async function refreshAll(currentQuery = searchQuery) {
    await bootstrap(currentQuery);
  }

  async function handleSaveBook(event: FormEvent) {
    event.preventDefault();
    if (!bookForm.category_id) {
      setMessage("Select a category for the book.");
      return;
    }
    const payload = {
      ...bookForm,
      tags: bookForm.tags.split(",").map((item) => item.trim()).filter(Boolean),
    };
    try {
      if (selectedBookId) {
        await updateBook(selectedBookId, payload);
        setMessage("Book updated successfully.");
      } else {
        await createBook(payload);
        setMessage("Book added successfully.");
      }
      setSelectedBookId(null);
      setBookForm({
        ...emptyBookForm,
        genre: catalogMeta.genres[0] || emptyBookForm.genre,
        category_id: catalogMeta.categories[0]?.id || 0,
      });
      await refreshAll();
    } catch (error) {
      setMessage(getErrorMessage(error));
    }
  }

  async function handleToggleAvailability(book: BookItem, available: boolean) {
    try {
      const result = await toggleBookAvailability(book.id, available);
      setMessage(result.message);
      await refreshAll();
    } catch (error) {
      setMessage(getErrorMessage(error));
    }
  }

  async function handleCreateStudent(event: FormEvent) {
    event.preventDefault();
    try {
      const result = await createStudent({
        ...studentForm,
        email: studentForm.email.trim() || undefined,
        avatar_url: studentForm.avatar_url.trim() || undefined,
      });
      setMessage(`${result.message} ID: ${result.student.student_id}`);
      setStudentForm({
        full_name: "",
        department: "School Library",
        class_name: "Class 8",
        phone: "",
        email: "",
        avatar_url: "",
      });
      setSelectedStudentId(result.student.id);
      setCardPreviewStudent(result.student);
      await refreshAll();
    } catch (error) {
      setMessage(getErrorMessage(error));
    }
  }

  async function handleIssueBook(studentId: number, bookId?: number) {
    const draft = issueDrafts[studentId];
    const resolvedBookId = bookId ?? draft?.bookId ?? 0;
    if (!resolvedBookId) {
      setMessage("Select a book before issuing.");
      return;
    }
    try {
      const result = await issueBookToStudent(studentId, resolvedBookId, draft?.note || "");
      setMessage(`Book issued. Due on ${result.due_date}. Stock now ${result.available_quantity}.`);
      setIssueDrafts((current) => ({ ...current, [studentId]: { bookId: 0, note: "" } }));
      setIssueBookSearch("");
      await refreshAll();
    } catch (error) {
      setMessage(getErrorMessage(error));
    }
  }

  async function handleReturnBook(loanId: number) {
    try {
      const result = await returnBook(loanId);
      setMessage(`Book returned. Fine Rs ${result.fine_amount.toFixed(0)}.`);
      await refreshAll();
    } catch (error) {
      setMessage(getErrorMessage(error));
    }
  }

  async function handleDeleteStudent(studentId: number) {
    const password = deletePasswordByStudent[studentId];
    if (!password) {
      setMessage("Enter admin password before deleting a student.");
      return;
    }
    try {
      const result = await deleteStudent(studentId, password);
      setMessage(result.message);
      setDeletePasswordByStudent((current) => ({ ...current, [studentId]: "" }));
      if (cardPreviewStudent?.id === studentId) {
        setCardPreviewStudent(null);
      }
      await refreshAll();
    } catch (error) {
      setMessage(getErrorMessage(error));
    }
  }

  function startEditBook(book: BookItem) {
    setSelectedBookId(book.id);
    navigateTo("inventory");
    setBookForm({
      title: book.title,
      subtitle: book.subtitle || "",
      author: book.author,
      isbn: book.isbn,
      publisher: book.publisher,
      genre: book.genre,
      rack_number: book.rack_number,
      quantity: book.quantity,
      available_quantity: book.available_quantity,
      description: book.description,
      cover_image_url: book.cover_image_url,
      language: book.language,
      publication_year: book.publication_year,
      pages: book.pages,
      tags: book.tags.join(", "),
      ai_summary: book.ai_summary,
      category_id: catalogMeta.categories.find((item) => item.name === book.category)?.id || catalogMeta.categories[0]?.id || 0,
    });
  }

  function updateIssueDraft(studentId: number, patch: Partial<{ bookId: number; note: string }>) {
    setIssueDrafts((current) => ({
      ...current,
      [studentId]: {
        bookId: patch.bookId ?? current[studentId]?.bookId ?? 0,
        note: patch.note ?? current[studentId]?.note ?? "",
      },
    }));
  }

  function openStudentCard(student: UserRosterItem) {
    setCardPreviewStudent(student);
    setSelectedStudentId(student.id);
    if (currentView !== "students") {
      navigateTo("students");
      window.setTimeout(() => {
        studentCardPanelRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 120);
      return;
    }
    studentCardPanelRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function openIssueDeskForStudent(student: UserRosterItem) {
    setSelectedStudentId(student.id);
    setStudentSearch(student.full_name);
    navigateTo("issue-desk");
  }

  const studentCardRecord = cardPreviewStudent ?? selectedStudent;
  const activeSection = currentView === "home" ? null : currentView;
  const activeSectionMeta = activeSection ? workspaceSections.find((section) => section.id === activeSection) ?? null : null;

  return (
    <div className="shell">
      <header
        className="sticky top-0 z-50 border-b backdrop-blur-xl"
        style={{ borderColor: "var(--line)", background: "color-mix(in srgb, var(--surface) 88%, transparent)" }}
      >
        <div className="section-shell flex items-center justify-between py-4">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[var(--navy)] text-white">
              <LibraryBig size={22} />
            </div>
            <div>
              <div className="text-sm font-semibold tracking-[0.2em] text-[var(--accent)]">LIBRARIAN CONTROL PANEL</div>
              <div className="text-xs text-[var(--muted)]">Inventory, issue, dues, and stock supervision</div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {token ? (
              <button className="btn-ghost" onClick={() => navigateTo("home")}>
                <Home size={18} />
                Home
              </button>
            ) : null}
            <button className="btn-ghost" onClick={() => setTheme((current) => (current === "light" ? "dark" : "light"))}>
              {theme === "light" ? <MoonStar size={18} /> : <SunMedium size={18} />}
            </button>
            {token ? (
              <button className="btn-ghost" onClick={() => setToken(null)}>
                <LogOut size={18} />
              </button>
            ) : null}
          </div>
        </div>
      </header>

      <main className="section-shell py-8">
        {!token ? (
          <GuestLogin
            busy={busy}
            message={message}
            loginForm={loginForm}
            setLoginForm={setLoginForm}
            handleLogin={handleLogin}
            overview={overview}
          />
        ) : (
          <div className="grid gap-6">
            <AuthenticatedHeader
              user={user}
              overview={overview}
              currentView={currentView}
              onNavigate={navigateTo}
            />

            {currentView === "home" ? (
              <HomeDashboard
                overview={overview}
                user={user}
                onNavigate={navigateTo}
              />
            ) : (
              <>
                <section className="panel">
                  <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
                    <div>
                      <p className="section-eyebrow">{activeSectionMeta?.hint || "Workspace"}</p>
                      <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">{activeSectionMeta?.title}</h2>
                      <p className="mt-2 text-sm text-[var(--muted)]">{activeSectionMeta?.subtitle}</p>
                    </div>
                    <div className="flex items-center gap-3 text-sm text-[var(--muted)]">
                      <ArrowLeft size={16} />
                      <span>Main dashboard</span>
                      <span>/</span>
                      <span className="font-medium text-[var(--text)]">{activeSectionMeta?.label}</span>
                    </div>
                  </div>
                </section>

                {currentView === "overview" ? <OverviewSection overview={overview} /> : null}
                {currentView === "inventory" ? (
                  <InventorySection
                    books={books}
                    searchQuery={searchQuery}
                    setSearchQuery={setSearchQuery}
                    handleSearch={handleSearch}
                    startEditBook={startEditBook}
                    handleToggleAvailability={handleToggleAvailability}
                    bookForm={bookForm}
                    setBookForm={setBookForm}
                    handleSaveBook={handleSaveBook}
                    selectedBookId={selectedBookId}
                    setSelectedBookId={setSelectedBookId}
                    catalogMeta={catalogMeta}
                  />
                ) : null}
                {currentView === "students" ? (
                  <StudentsSection
                    studentForm={studentForm}
                    setStudentForm={setStudentForm}
                    handleCreateStudent={handleCreateStudent}
                    studentCardRecord={studentCardRecord}
                    studentCardPanelRef={studentCardPanelRef}
                    openStudentCard={openStudentCard}
                    printLibraryCard={printLibraryCard}
                    downloadLibraryCardPdf={downloadLibraryCardPdf}
                    students={students}
                    filteredStudents={filteredStudents}
                    studentSearch={studentSearch}
                    setStudentSearch={setStudentSearch}
                    deletePasswordByStudent={deletePasswordByStudent}
                    setDeletePasswordByStudent={setDeletePasswordByStudent}
                    handleDeleteStudent={handleDeleteStudent}
                    openIssueDeskForStudent={openIssueDeskForStudent}
                  />
                ) : null}
                {currentView === "issue-desk" ? (
                  <IssueDeskSection
                    filteredStudents={filteredStudents}
                    studentSearch={studentSearch}
                    setStudentSearch={setStudentSearch}
                    selectedStudent={selectedStudent}
                    setSelectedStudentId={setSelectedStudentId}
                    issueDrafts={issueDrafts}
                    updateIssueDraft={updateIssueDraft}
                    issueBookSearch={issueBookSearch}
                    setIssueBookSearch={setIssueBookSearch}
                    issueDeskBooks={issueDeskBooks}
                    handleIssueBook={handleIssueBook}
                    printLibraryCard={printLibraryCard}
                    downloadLibraryCardPdf={downloadLibraryCardPdf}
                  />
                ) : null}
                {currentView === "dues" ? (
                  <DuesSection
                    loans={loans}
                    dues={dues}
                    handleReturnBook={handleReturnBook}
                    finePerDay={overview?.operations.fine_per_day || 20}
                  />
                ) : null}
                {currentView === "analytics" ? <AnalyticsSection overview={overview} /> : null}
              </>
            )}

            <div className="rounded-[22px] border px-5 py-4 text-sm text-[var(--muted)]" style={{ borderColor: "var(--line)" }}>
              {message}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

function GuestLogin({
  busy,
  message,
  loginForm,
  setLoginForm,
  handleLogin,
  overview,
}: {
  busy: boolean;
  message: string;
  loginForm: { email: string; password: string };
  setLoginForm: (value: { email: string; password: string }) => void;
  handleLogin: (event: FormEvent) => Promise<void>;
  overview: DashboardOverview | null;
}) {
  return (
    <section className="overflow-hidden rounded-[36px] border" style={{ borderColor: "var(--line)", background: "var(--surface)" }}>
      <div className="grid lg:grid-cols-[1.1fr_0.9fr]">
        <div className="relative min-h-[460px] overflow-hidden">
          <video className="absolute inset-0 h-full w-full object-cover" autoPlay muted loop playsInline preload="auto" poster="/media/library/library-01.jpg">
            <source src={libraryVideo} type="video/mp4" />
          </video>
          <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(8,17,31,0.92)_0%,rgba(8,17,31,0.84)_48%,rgba(8,17,31,0.56)_100%)] backdrop-blur-[2px]" />
          <div className="relative z-10 flex h-full flex-col justify-between p-8 text-white lg:p-10">
            <div>
              <div className="section-eyebrow text-[var(--accent)]">Indian Library Admin System</div>
              <h1 className="mt-4 max-w-2xl text-4xl font-semibold leading-tight lg:text-5xl">
                Librarian dashboard for books, students, issue control, library cards, and dues follow-up.
              </h1>
              <p className="mt-5 max-w-2xl text-sm leading-7 text-slate-200 lg:text-base">
                This system is structured for school and college libraries where the admin needs section-wise workflow instead of one mixed dashboard.
              </p>
            </div>
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <LoginStat label="Catalog" value={`${overview?.stats.total_books || 560}+`} hint="Books with cover images" />
              <LoginStat label="Cards" value="Live" hint="Library card preview and print" />
              <LoginStat label="Fine Rule" value="Rs 20" hint="Per day after 7 days" />
              <LoginStat label="Issue Limit" value="3" hint="Books per student" />
            </div>
          </div>
        </div>

        <div className="p-6 lg:p-8">
          <Panel className="h-full">
            <SectionHeading
              eyebrow="Admin Login"
              title="Sign in to the librarian dashboard"
              subtitle="Each section opens as a separate workspace after login. Student registration, issue desk, dues, and analytics are split into dedicated views."
            />
            <form className="mt-8 grid gap-4" onSubmit={handleLogin}>
              <Field label="Email">
                <input type="email" value={loginForm.email} onChange={(event) => setLoginForm({ ...loginForm, email: event.target.value })} />
              </Field>
              <Field label="Password">
                <input type="password" value={loginForm.password} onChange={(event) => setLoginForm({ ...loginForm, password: event.target.value })} />
              </Field>
              <Button type="submit" disabled={busy}>
                {busy ? "Authorizing..." : "Open Admin Panel"}
              </Button>
            </form>
            <div className="mt-5 rounded-2xl bg-[var(--accent-soft)] p-4 text-sm text-[var(--text)]">
              Demo admin: <strong>admin@aetherlibrary.com</strong> / <strong>Admin@123</strong>
            </div>
            <div className="mt-5 rounded-2xl border p-4 text-sm text-[var(--muted)]" style={{ borderColor: "var(--line)" }}>
              {message}
            </div>
          </Panel>
        </div>
      </div>
    </section>
  );
}

function AuthenticatedHeader({
  user,
  overview,
  currentView,
  onNavigate,
}: {
  user: SessionUser | null;
  overview: DashboardOverview | null;
  currentView: WorkspaceView;
  onNavigate: (view: WorkspaceView) => void;
}) {
  return (
    <section className="overflow-hidden rounded-[36px] border" style={{ borderColor: "var(--line)", background: "var(--surface)" }}>
      <div className="grid lg:grid-cols-[1.1fr_0.9fr]">
        <div className="relative min-h-[360px] overflow-hidden">
          <video className="absolute inset-0 h-full w-full object-cover" autoPlay muted loop playsInline preload="auto" poster="/media/library/library-01.jpg">
            <source src={libraryVideo} type="video/mp4" />
          </video>
          <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(8,17,31,0.92)_0%,rgba(8,17,31,0.84)_48%,rgba(8,17,31,0.56)_100%)] backdrop-blur-[2px]" />
          <div className="relative z-10 flex h-full flex-col justify-between p-8 text-white lg:p-10">
            <div>
              <div className="section-eyebrow text-[var(--accent)]">Librarian Workspace</div>
              <h1 className="mt-4 max-w-2xl text-3xl font-semibold leading-tight lg:text-4xl">
                {currentView === "home"
                  ? "Open one section at a time for cleaner dashboard control."
                  : "This screen is focused only on the selected section so the workflow stays clear."}
              </h1>
              <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-200">
                Use Home for the summary, then open Inventory, Students, Issue Desk, Dues, or Analytics as dedicated pages.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <Badge>{user?.full_name || "Admin"}</Badge>
              <Badge>{user?.role || "admin"}</Badge>
              <Badge>{overview?.brand.institution || "Campus Library"}</Badge>
            </div>
          </div>
        </div>

        <div className="grid gap-4 p-6 lg:p-8 md:grid-cols-2">
          <HeaderMetric label="Today" value={String(overview?.operations.today_visitors || 0)} hint="Library visitors recorded" />
          <HeaderMetric
            label="Seats"
            value={`${overview?.operations.occupied_seats || 0}/${overview?.operations.seat_capacity || 0}`}
            hint="Occupied reading seats"
          />
          <HeaderMetric label="Reservation Queue" value={String(overview?.operations.reservation_queue || 0)} hint="Books waiting in queue" />
          <div className="rounded-[24px] border p-4" style={{ borderColor: "var(--line)" }}>
            <div className="text-xs uppercase tracking-[0.18em] text-[var(--muted)]">Quick Action</div>
            <div className="mt-3 text-lg font-semibold text-[var(--text)]">Open Home</div>
            <div className="mt-1 text-sm text-[var(--muted)]">Return to the main dashboard whenever you need another module.</div>
            <Button className="mt-4" type="button" onClick={() => onNavigate("home")}>
              <Home size={16} />
              Home
            </Button>
          </div>
        </div>
      </div>
    </section>
  );
}

function HomeDashboard({
  overview,
  user,
  onNavigate,
}: {
  overview: DashboardOverview | null;
  user: SessionUser | null;
  onNavigate: (view: WorkspaceView) => void;
}) {
  return (
    <>
      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-6">
        <StatCard label="Books in catalog" value={overview?.stats.total_books || 0} icon={BookCopy} tone="accent" />
        <StatCard label="Students" value={overview?.stats.total_students || 0} icon={Users} />
        <StatCard label="Issued books" value={overview?.stats.issued_books || 0} icon={BookUp} />
        <StatCard label="Low stock" value={overview?.stats.low_stock_books || 0} icon={AlertTriangle} />
        <StatCard label="Unavailable" value={overview?.stats.unavailable_books || 0} icon={ShieldCheck} />
        <StatCard label="Pending dues" value={`Rs ${(overview?.stats.pending_fines || 0).toFixed(0)}`} icon={CreditCard} />
      </div>

      <section className="panel">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="section-eyebrow">Home Dashboard</p>
            <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">Open the exact section you want to work on</h2>
            <p className="mt-2 text-sm text-[var(--muted)]">
              Logged in as {user?.full_name || "Administrator"}. Each card below opens a dedicated page for that workflow.
            </p>
          </div>
          <Badge>Section-wise navigation</Badge>
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {workspaceSections.map((section) => {
            const Icon = section.icon;
            return (
              <button
                key={section.id}
                type="button"
                className="workspace-tab flex flex-col items-start rounded-[28px] p-6"
                onClick={() => onNavigate(section.id)}
              >
                <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[var(--accent-soft)] text-[var(--accent)]">
                  <Icon size={20} />
                </div>
                <div className="mt-5 text-xl font-semibold text-[var(--text)]">{section.label}</div>
                <div className="mt-2 text-sm text-[var(--muted)]">{section.subtitle}</div>
                <div className="mt-5 text-sm font-medium text-[var(--accent)]">Open {section.label}</div>
              </button>
            );
          })}
        </div>
      </section>
    </>
  );
}

function OverviewSection({ overview }: { overview: DashboardOverview | null }) {
  return (
    <div className="grid gap-6 xl:grid-cols-[1fr_1fr]">
      <Panel>
        <SectionHeading
          eyebrow="Workspace Summary"
          title="Current operational snapshot"
          subtitle="Use this page as the daily entry for counts, low-stock supervision, active circulation, and institution-level signals."
        />
        <div className="mt-6 grid gap-4 sm:grid-cols-2">
          <StatCard label="Total titles" value={overview?.stats.total_titles || 0} />
          <StatCard label="Reservations" value={overview?.stats.total_reservations || 0} />
          <StatCard label="Active users" value={overview?.stats.active_users || 0} />
          <StatCard label="Digital assets" value={overview?.operations.digital_assets || 0} />
        </div>
      </Panel>

      <Panel>
        <SectionHeading
          eyebrow="Popular Titles"
          title="Most issued books right now"
          subtitle="Quick visibility into which titles are being used the most by students."
        />
        <div className="mt-6 space-y-4">
          {(overview?.popular_books || []).slice(0, 6).map((book) => (
            <div key={book.title} className="rounded-[22px] border p-4" style={{ borderColor: "var(--line)" }}>
              <div className="flex items-center justify-between gap-4">
                <div>
                  <div className="font-semibold text-[var(--text)]">{book.title}</div>
                  <div className="mt-1 text-sm text-[var(--muted)]">{book.issues} total issues</div>
                </div>
                <Badge>{book.rating.toFixed(1)} rating</Badge>
              </div>
            </div>
          ))}
        </div>
      </Panel>
    </div>
  );
}

function InventorySection({
  books,
  searchQuery,
  setSearchQuery,
  handleSearch,
  startEditBook,
  handleToggleAvailability,
  bookForm,
  setBookForm,
  handleSaveBook,
  selectedBookId,
  setSelectedBookId,
  catalogMeta,
}: {
  books: BookItem[];
  searchQuery: string;
  setSearchQuery: (value: string) => void;
  handleSearch: (event?: FormEvent) => Promise<void>;
  startEditBook: (book: BookItem) => void;
  handleToggleAvailability: (book: BookItem, available: boolean) => Promise<void>;
  bookForm: typeof emptyBookForm;
  setBookForm: React.Dispatch<React.SetStateAction<typeof emptyBookForm>>;
  handleSaveBook: (event: FormEvent) => Promise<void>;
  selectedBookId: number | null;
  setSelectedBookId: (value: number | null) => void;
  catalogMeta: CatalogMeta;
}) {
  return (
    <div className="grid gap-6 xl:grid-cols-[1.05fr_0.95fr]">
      <Panel>
        <div className="flex items-center justify-between">
          <div>
            <p className="section-eyebrow">Inventory Search</p>
            <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">All books and stock control</h2>
          </div>
          <Badge>{books.length} shown</Badge>
        </div>
        <form className="mt-6 flex flex-col gap-3 lg:flex-row" onSubmit={handleSearch}>
          <input value={searchQuery} onChange={(event) => setSearchQuery(event.target.value)} placeholder="Search title, author, ISBN, or category" />
          <Button type="submit">
            <Search size={16} />
            Search
          </Button>
        </form>
        <div className="mt-6 grid max-h-[820px] gap-4 overflow-auto pr-1 xl:grid-cols-2">
          {books.map((book) => (
            <div key={book.id} className="rounded-[24px] border p-4" style={{ borderColor: "var(--line)" }}>
              <div className="flex gap-4">
                <img src={book.cover_image_url} alt={book.title} className="h-28 w-20 rounded-2xl object-cover" />
                <div className="min-w-0 flex-1">
                  <div className="flex items-start justify-between gap-3">
                    <div className="text-xl font-semibold text-[var(--text)]">{book.title}</div>
                    <Badge>{book.available_quantity > 0 && book.availability_status !== "unavailable" ? "Available" : "Not available"}</Badge>
                  </div>
                  <div className="mt-2 text-sm text-[var(--muted)]">{book.author}</div>
                  <div className="mt-4 space-y-1 text-sm text-[var(--muted)]">
                    <div>Stock {book.available_quantity}/{book.quantity}</div>
                    <div>Shelf {book.shelf_location}</div>
                    <div>ISBN {book.isbn}</div>
                  </div>
                </div>
              </div>
              <div className="mt-5 flex flex-wrap gap-2">
                <Button type="button" variant="secondary" onClick={() => startEditBook(book)}>
                  Edit
                </Button>
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => handleToggleAvailability(book, book.availability_status === "unavailable")}
                >
                  {book.availability_status === "unavailable" ? "Mark available" : "Mark not available"}
                </Button>
              </div>
            </div>
          ))}
        </div>
      </Panel>

      <Panel>
        <SectionHeading
          eyebrow="Book Entry"
          title={selectedBookId ? "Update selected book" : "Add a new library book"}
          subtitle="Use this page for stock corrections, new arrivals, quantity updates, or shelf reassignment."
        />
        <form className="mt-6 grid gap-4" onSubmit={handleSaveBook}>
          <Field label="Title">
            <input value={bookForm.title} onChange={(event) => setBookForm((current) => ({ ...current, title: event.target.value }))} />
          </Field>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Author">
              <input value={bookForm.author} onChange={(event) => setBookForm((current) => ({ ...current, author: event.target.value }))} />
            </Field>
            <Field label="ISBN">
              <input value={bookForm.isbn} onChange={(event) => setBookForm((current) => ({ ...current, isbn: event.target.value }))} />
            </Field>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Publisher">
              <input value={bookForm.publisher} onChange={(event) => setBookForm((current) => ({ ...current, publisher: event.target.value }))} />
            </Field>
            <Field label="Genre">
              <input value={bookForm.genre} onChange={(event) => setBookForm((current) => ({ ...current, genre: event.target.value }))} />
            </Field>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Category">
              <select value={bookForm.category_id} onChange={(event) => setBookForm((current) => ({ ...current, category_id: Number(event.target.value) }))}>
                {catalogMeta.categories.map((category) => (
                  <option key={category.id} value={category.id}>
                    {category.name}
                  </option>
                ))}
              </select>
            </Field>
            <Field label="Shelf">
              <input value={bookForm.rack_number} onChange={(event) => setBookForm((current) => ({ ...current, rack_number: event.target.value }))} />
            </Field>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Quantity">
              <input
                type="number"
                value={bookForm.quantity}
                onChange={(event) => setBookForm((current) => ({ ...current, quantity: Number(event.target.value) }))}
              />
            </Field>
            <Field label="Available quantity">
              <input
                type="number"
                value={bookForm.available_quantity}
                onChange={(event) => setBookForm((current) => ({ ...current, available_quantity: Number(event.target.value) }))}
              />
            </Field>
          </div>
          <Field label="Cover image URL">
            <input value={bookForm.cover_image_url} onChange={(event) => setBookForm((current) => ({ ...current, cover_image_url: event.target.value }))} />
          </Field>
          <Field label="Description">
            <textarea rows={4} value={bookForm.description} onChange={(event) => setBookForm((current) => ({ ...current, description: event.target.value }))} />
          </Field>
          <div className="flex flex-wrap gap-3">
            <Button type="submit">{selectedBookId ? "Update book" : "Add book"}</Button>
            {selectedBookId ? (
              <Button
                type="button"
                variant="secondary"
                onClick={() => {
                  setSelectedBookId(null);
                  setBookForm({
                    ...emptyBookForm,
                    genre: catalogMeta.genres[0] || emptyBookForm.genre,
                    category_id: catalogMeta.categories[0]?.id || 0,
                  });
                }}
              >
                Clear form
              </Button>
            ) : null}
          </div>
        </form>
      </Panel>
    </div>
  );
}

function StudentsSection({
  studentForm,
  setStudentForm,
  handleCreateStudent,
  studentCardRecord,
  studentCardPanelRef,
  openStudentCard,
  printLibraryCard,
  downloadLibraryCardPdf,
  students,
  filteredStudents,
  studentSearch,
  setStudentSearch,
  deletePasswordByStudent,
  setDeletePasswordByStudent,
  handleDeleteStudent,
  openIssueDeskForStudent,
}: {
  studentForm: {
    full_name: string;
    department: string;
    class_name: string;
    phone: string;
    email: string;
    avatar_url: string;
  };
  setStudentForm: React.Dispatch<
    React.SetStateAction<{
      full_name: string;
      department: string;
      class_name: string;
      phone: string;
      email: string;
      avatar_url: string;
    }>
  >;
  handleCreateStudent: (event: FormEvent) => Promise<void>;
  studentCardRecord: UserRosterItem | null;
  studentCardPanelRef: React.RefObject<HTMLDivElement | null>;
  openStudentCard: (student: UserRosterItem) => void;
  printLibraryCard: (student: UserRosterItem) => void;
  downloadLibraryCardPdf: (student: UserRosterItem) => void;
  students: UserRosterItem[];
  filteredStudents: UserRosterItem[];
  studentSearch: string;
  setStudentSearch: (value: string) => void;
  deletePasswordByStudent: Record<number, string>;
  setDeletePasswordByStudent: React.Dispatch<React.SetStateAction<Record<number, string>>>;
  handleDeleteStudent: (studentId: number) => Promise<void>;
  openIssueDeskForStudent: (student: UserRosterItem) => void;
}) {
  return (
    <div className="grid gap-6">
      <div className="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
        <Panel>
          <SectionHeading
            eyebrow="Student Register"
            title="Add a student"
            subtitle="As soon as a student is added, the library card preview appears on the right side with a print option."
          />
          <form className="mt-6 grid gap-4" onSubmit={handleCreateStudent}>
            <Field label="Student name">
              <input value={studentForm.full_name} onChange={(event) => setStudentForm((current) => ({ ...current, full_name: event.target.value }))} />
            </Field>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Department / Section">
                <input value={studentForm.department} onChange={(event) => setStudentForm((current) => ({ ...current, department: event.target.value }))} />
              </Field>
              <Field label="Class">
                <input value={studentForm.class_name} onChange={(event) => setStudentForm((current) => ({ ...current, class_name: event.target.value }))} />
              </Field>
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Phone">
                <input value={studentForm.phone} onChange={(event) => setStudentForm((current) => ({ ...current, phone: event.target.value }))} />
              </Field>
              <Field label="Email (optional)">
                <input value={studentForm.email} onChange={(event) => setStudentForm((current) => ({ ...current, email: event.target.value }))} />
              </Field>
            </div>
            <Field label="Photo URL (optional)">
              <input value={studentForm.avatar_url} onChange={(event) => setStudentForm((current) => ({ ...current, avatar_url: event.target.value }))} />
            </Field>
            <Button type="submit">
              <UserPlus size={16} />
              Add student
            </Button>
          </form>
        </Panel>

        <Panel className="" >
          <div ref={studentCardPanelRef}>
          <div className="flex items-center justify-between gap-4">
            <div>
              <p className="section-eyebrow">Library Card</p>
              <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">Card preview and print</h2>
            </div>
            {studentCardRecord ? (
              <div className="flex flex-wrap gap-3">
                <Button type="button" variant="secondary" onClick={() => printLibraryCard(studentCardRecord)}>
                  <Printer size={16} />
                  Print card
                </Button>
                <Button type="button" variant="secondary" onClick={() => downloadLibraryCardPdf(studentCardRecord)}>
                  <Save size={16} />
                  Save card PDF
                </Button>
              </div>
            ) : null}
          </div>
          <div className="mt-6">
            <LibraryCardPreview student={studentCardRecord} />
          </div>
          </div>
        </Panel>
      </div>

      <Panel>
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="section-eyebrow">Registered Students</p>
            <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">Student records with card access and safe delete control</h2>
          </div>
          <Badge>{students.length} students</Badge>
        </div>
        <div className="mt-6">
          <input value={studentSearch} onChange={(event) => setStudentSearch(event.target.value)} placeholder="Search by student name, ID, phone, or class" />
        </div>
        <div className="mt-6 max-h-[760px] overflow-auto">
          <div className="space-y-4">
            {filteredStudents.map((student) => {
              const info = splitStudentDepartment(student.department);
              return (
                <div key={student.id} className="rounded-[24px] border p-4" style={{ borderColor: "var(--line)" }}>
                  <div className="flex flex-col gap-4 xl:flex-row xl:items-start xl:justify-between">
                    <div>
                      <div className="text-lg font-semibold text-[var(--text)]">{student.full_name}</div>
                      <div className="mt-1 text-sm text-[var(--muted)]">{student.student_id || "No ID"} | {info.department}</div>
                      <div className="mt-1 text-sm text-[var(--muted)]">Class {info.className} | Phone {student.phone || "No phone"}</div>
                      <div className="mt-2 flex flex-wrap gap-2">
                        <Badge>Active books {student.active_books}</Badge>
                        <Badge>Pending dues Rs {student.pending_dues.toFixed(0)}</Badge>
                      </div>
                    </div>
                    <div className="grid gap-3 xl:w-[520px]">
                      <div className="grid gap-3 sm:grid-cols-2">
                        <Button type="button" variant="secondary" onClick={() => openIssueDeskForStudent(student)}>
                          <BookOpenCheck size={16} />
                          Open issue desk
                        </Button>
                        <Button type="button" variant="secondary" onClick={() => openStudentCard(student)}>
                          <IdCard size={16} />
                          View card
                        </Button>
                      </div>
                      <div className="grid gap-3 sm:grid-cols-[1fr_auto]">
                        <input
                          type="password"
                          placeholder="Admin password for delete"
                          value={deletePasswordByStudent[student.id] || ""}
                          onChange={(event) =>
                            setDeletePasswordByStudent((current) => ({
                              ...current,
                              [student.id]: event.target.value,
                            }))
                          }
                        />
                        <Button type="button" variant="secondary" onClick={() => handleDeleteStudent(student.id)}>
                          <Trash2 size={16} />
                          Delete
                        </Button>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </Panel>
    </div>
  );
}

function IssueDeskSection({
  filteredStudents,
  studentSearch,
  setStudentSearch,
  selectedStudent,
  setSelectedStudentId,
  issueDrafts,
  updateIssueDraft,
  issueBookSearch,
  setIssueBookSearch,
  issueDeskBooks,
  handleIssueBook,
  printLibraryCard,
  downloadLibraryCardPdf,
}: {
  filteredStudents: UserRosterItem[];
  studentSearch: string;
  setStudentSearch: (value: string) => void;
  selectedStudent: UserRosterItem | null;
  setSelectedStudentId: (value: number | null) => void;
  issueDrafts: Record<number, { bookId: number; note: string }>;
  updateIssueDraft: (studentId: number, patch: Partial<{ bookId: number; note: string }>) => void;
  issueBookSearch: string;
  setIssueBookSearch: (value: string) => void;
  issueDeskBooks: BookItem[];
  handleIssueBook: (studentId: number, bookId?: number) => Promise<void>;
  printLibraryCard: (student: UserRosterItem) => void;
  downloadLibraryCardPdf: (student: UserRosterItem) => void;
}) {
  return (
    <div className="grid gap-6 xl:grid-cols-[0.88fr_1.12fr]">
      <Panel>
        <SectionHeading
          eyebrow="Student Finder"
          title="Search a student and open issue controls"
          subtitle="This page is only for the issue workflow. Student search and issue actions are intentionally separated from the rest of the dashboard."
        />
        <div className="mt-6">
          <input value={studentSearch} onChange={(event) => setStudentSearch(event.target.value)} placeholder="Search student by name, ID, phone, or class" />
        </div>
        <div className="mt-6 grid gap-3">
          {filteredStudents.slice(0, 10).map((student) => {
            const info = splitStudentDepartment(student.department);
            const active = selectedStudent?.id === student.id;
            return (
              <button
                key={student.id}
                type="button"
                className={`student-search-card ${active ? "student-search-card-active" : ""}`}
                onClick={() => setSelectedStudentId(student.id)}
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="text-left">
                    <div className="text-base font-semibold text-[var(--text)]">{student.full_name}</div>
                    <div className="mt-1 text-sm text-[var(--muted)]">{student.student_id || "No ID"} | {info.department}</div>
                    <div className="mt-1 text-sm text-[var(--muted)]">Class {info.className} | Phone {student.phone || "No phone"}</div>
                  </div>
                  <Badge>{student.active_books}/3 books</Badge>
                </div>
              </button>
            );
          })}
        </div>
      </Panel>

      <Panel>
        {selectedStudent ? (
          <>
            <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
              <div>
                <p className="section-eyebrow">Issue Desk</p>
                <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">{selectedStudent.full_name}</h2>
                <div className="mt-3 flex flex-wrap gap-2">
                  <Badge>{selectedStudent.student_id || "No ID"}</Badge>
                  <Badge>{splitStudentDepartment(selectedStudent.department).department}</Badge>
                  <Badge>Class {splitStudentDepartment(selectedStudent.department).className}</Badge>
                  <Badge>Phone {selectedStudent.phone || "No phone"}</Badge>
                </div>
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="rounded-[22px] border p-4" style={{ borderColor: "var(--line)" }}>
                  <div className="text-xs uppercase tracking-[0.18em] text-[var(--muted)]">Active Books</div>
                  <div className="mt-2 text-2xl font-semibold text-[var(--text)]">{selectedStudent.active_books}/3</div>
                </div>
                <div className="rounded-[22px] border p-4" style={{ borderColor: "var(--line)" }}>
                  <div className="text-xs uppercase tracking-[0.18em] text-[var(--muted)]">Pending Dues</div>
                  <div className="mt-2 text-2xl font-semibold text-[var(--text)]">Rs {selectedStudent.pending_dues.toFixed(0)}</div>
                </div>
                <div className="grid gap-3 sm:col-span-2 sm:grid-cols-2">
                  <Button type="button" variant="secondary" onClick={() => printLibraryCard(selectedStudent)}>
                    <Printer size={16} />
                    Print student card
                  </Button>
                  <Button type="button" variant="secondary" onClick={() => downloadLibraryCardPdf(selectedStudent)}>
                    <Save size={16} />
                    Save card PDF
                  </Button>
                </div>
              </div>
            </div>

            <div className="mt-8 grid gap-4">
              <Field label="Issue note">
                <input
                  placeholder="Optional note for this issue"
                  value={issueDrafts[selectedStudent.id]?.note || ""}
                  onChange={(event) => updateIssueDraft(selectedStudent.id, { note: event.target.value })}
                />
              </Field>
              <Field label="Search book to issue">
                <input value={issueBookSearch} onChange={(event) => setIssueBookSearch(event.target.value)} placeholder="Search by title, author, genre, or ISBN" />
              </Field>
            </div>

            <div className="mt-6 grid gap-4">
              {issueDeskBooks.map((book) => (
                <div key={book.id} className="rounded-[24px] border p-4" style={{ borderColor: "var(--line)" }}>
                  <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
                    <div className="flex gap-4">
                      <img src={book.cover_image_url} alt={book.title} className="h-24 w-16 rounded-2xl object-cover" />
                      <div>
                        <div className="text-base font-semibold text-[var(--text)]">{book.title}</div>
                        <div className="mt-1 text-sm text-[var(--muted)]">{book.author}</div>
                        <div className="mt-2 text-sm text-[var(--muted)]">
                          Stock {book.available_quantity}/{book.quantity} | Shelf {book.shelf_location}
                        </div>
                      </div>
                    </div>
                    <div className="flex flex-col items-start gap-3 md:items-end">
                      <Badge>{book.available_quantity} available</Badge>
                      <div className="flex gap-2">
                        <Button type="button" variant="secondary" onClick={() => updateIssueDraft(selectedStudent.id, { bookId: book.id })}>
                          Select
                        </Button>
                        <Button type="button" onClick={() => handleIssueBook(selectedStudent.id, book.id)}>
                          <BookPlus size={16} />
                          Issue now
                        </Button>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </>
        ) : (
          <SectionHeading
            eyebrow="Issue Desk"
            title="Select a student first"
            subtitle="Search a student from the left side. Their class and phone details will appear here, then you can issue a book."
          />
        )}
      </Panel>
    </div>
  );
}

function DuesSection({
  loans,
  dues,
  handleReturnBook,
  finePerDay,
}: {
  loans: LoanItem[];
  dues: DueItem[];
  handleReturnBook: (loanId: number) => Promise<void>;
  finePerDay: number;
}) {
  return (
    <div className="grid gap-6 xl:grid-cols-[1fr_1fr]">
      <Panel>
        <div className="flex items-center justify-between">
          <div>
            <p className="section-eyebrow">Current Issues</p>
            <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">Books currently issued to students</h2>
          </div>
          <Badge>7-day due cycle</Badge>
        </div>
        <div className="mt-6 table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Student</th>
                <th>Book</th>
                <th>Due date</th>
                <th>Fine</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {loans.slice(0, 40).map((loan) => (
                <tr key={loan.id}>
                  <td>
                    <div className="font-semibold text-[var(--text)]">{loan.student_name}</div>
                    <div className="mt-1 text-xs text-[var(--muted)]">{loan.student_id} | {loan.phone || "No phone"}</div>
                  </td>
                  <td>
                    <div className="font-semibold text-[var(--text)]">{loan.book_title}</div>
                    <div className="mt-1 text-xs text-[var(--muted)]">{loan.status}</div>
                  </td>
                  <td>{formatDate(loan.due_date)}</td>
                  <td>Rs {loan.fine_amount.toFixed(0)}</td>
                  <td>
                    {loan.status === "issued" || loan.status === "overdue" ? (
                      <button className="btn-ghost" type="button" onClick={() => handleReturnBook(loan.id)}>
                        Return
                      </button>
                    ) : (
                      <span className="text-xs text-[var(--muted)]">Closed</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>

      <Panel>
        <div className="flex items-center justify-between">
          <div>
            <p className="section-eyebrow">Dues Register</p>
            <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">Overdue list with phone, book, and pending rupees</h2>
          </div>
          <Badge>Rs {finePerDay}/day</Badge>
        </div>
        <div className="mt-6 table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Phone</th>
                <th>Book</th>
                <th>Overdue</th>
                <th>Pending</th>
              </tr>
            </thead>
            <tbody>
              {dues.slice(0, 40).map((due) => (
                <tr key={due.loan_id}>
                  <td>
                    <div className="font-semibold text-[var(--text)]">{due.student_name}</div>
                    <div className="mt-1 text-xs text-[var(--muted)]">{due.student_id}</div>
                  </td>
                  <td>{due.phone || "No phone"}</td>
                  <td>{due.book_title}</td>
                  <td>{due.days_overdue} days</td>
                  <td>Rs {due.pending_rupees.toFixed(0)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </div>
  );
}

function AnalyticsSection({ overview }: { overview: DashboardOverview | null }) {
  return (
    <div className="grid gap-6 xl:grid-cols-[1fr_1fr]">
      <Panel>
        <div className="flex items-center justify-between">
          <div>
            <p className="section-eyebrow">Inventory Analytics</p>
            <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">Demand by category</h2>
          </div>
          <Badge>Librarian insights</Badge>
        </div>
        <div className="mt-6 h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={overview?.charts.category_demand || []}>
              <CartesianGrid vertical={false} stroke="rgba(148,163,184,0.22)" />
              <XAxis dataKey="label" stroke="var(--muted)" />
              <YAxis stroke="var(--muted)" />
              <Tooltip />
              <Bar dataKey="value" fill="#10233f" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Panel>

      <Panel>
        <div className="flex items-center justify-between">
          <div>
            <p className="section-eyebrow">Circulation Split</p>
            <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">Issued, returned, and overdue mix</h2>
          </div>
          <Badge>Auto updated</Badge>
        </div>
        <div className="mt-6 h-72">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie data={overview?.status_breakdown || []} dataKey="value" nameKey="name" innerRadius={58} outerRadius={98}>
                {(overview?.status_breakdown || []).map((entry, index) => (
                  <Cell key={entry.name} fill={["#10233f", "#c59a3d", "#1f7a5c", "#b45309"][index % 4]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </Panel>
    </div>
  );
}

function LoginStat({ label, value, hint }: { label: string; value: string; hint: string }) {
  return (
    <div className="rounded-[24px] border border-white/10 bg-white/10 p-4 backdrop-blur">
      <div className="text-xs uppercase tracking-[0.18em] text-slate-200">{label}</div>
      <div className="mt-2 text-2xl font-semibold">{value}</div>
      <div className="mt-1 text-xs text-slate-300">{hint}</div>
    </div>
  );
}

function HeaderMetric({ label, value, hint }: { label: string; value: string; hint: string }) {
  return (
    <div className="rounded-[24px] border p-4" style={{ borderColor: "var(--line)" }}>
      <div className="text-xs uppercase tracking-[0.18em] text-[var(--muted)]">{label}</div>
      <div className="mt-2 text-3xl font-semibold text-[var(--text)]">{value}</div>
      <div className="mt-1 text-sm text-[var(--muted)]">{hint}</div>
    </div>
  );
}

function LibraryCardPreview({ student }: { student: UserRosterItem | null }) {
  if (!student) {
    return (
      <div className="flex min-h-[320px] items-center justify-center rounded-[28px] border border-dashed p-8 text-center text-[var(--muted)]" style={{ borderColor: "var(--line)" }}>
        Add a student or click “View card” on an existing student to preview the library card here.
      </div>
    );
  }

  const card = buildCardFromStudent(student);
  const info = splitStudentDepartment(student.department);

  return (
    <div className="rounded-[32px] border p-6 text-white" style={{ borderColor: "rgba(255,255,255,0.08)", background: "linear-gradient(135deg, #10233f 0%, #1b3457 64%, #c59a3d 160%)" }}>
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="text-xs font-semibold uppercase tracking-[0.28em] text-slate-300">Library Membership Card</div>
          <div className="mt-3 text-2xl font-semibold">{card.member_name}</div>
          <div className="mt-2 text-sm text-slate-200">{card.card_number}</div>
        </div>
        <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-white/12">
          {card.avatar_url ? <img src={card.avatar_url} alt={card.member_name} className="h-full w-full rounded-2xl object-cover" /> : <IdCard size={28} />}
        </div>
      </div>

      <div className="mt-8 grid gap-4 sm:grid-cols-2">
        <CardLine label="Student ID" value={card.student_id || student.student_id || "Pending"} />
        <CardLine label="Department" value={info.department} />
        <CardLine label="Class" value={info.className} />
        <CardLine label="Phone" value={card.phone || student.phone || "Not added"} />
        <CardLine label="Issued On" value={formatDate(card.issued_on)} />
        <CardLine label="Valid Till" value={formatDate(card.valid_till)} />
      </div>
    </div>
  );
}

function CardLine({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-[20px] bg-white/8 p-4">
      <div className="text-xs uppercase tracking-[0.18em] text-slate-300">{label}</div>
      <div className="mt-2 text-sm font-medium text-white">{value}</div>
    </div>
  );
}

function buildCardFromStudent(student: UserRosterItem): LibraryCard {
  const existing = student.library_card;
  if (existing) {
    return existing;
  }
  const issued = student.created_at ? student.created_at.slice(0, 10) : new Date().toISOString().slice(0, 10);
  const validYear = new Date(issued).getFullYear() + 4;
  return {
    card_number: `ALOS-${student.student_id || `LIB-${String(student.id).padStart(5, "0")}`}`,
    member_name: student.full_name,
    department: student.department,
    student_id: student.student_id,
    phone: student.phone,
    email: student.email,
    avatar_url: student.avatar_url,
    status: student.is_active ? "active" : "inactive",
    issued_on: issued,
    valid_till: `${validYear}-03-31`,
  };
}

function printLibraryCard(student: UserRosterItem) {
  const card = buildCardFromStudent(student);
  const info = splitStudentDepartment(student.department);
  const html = `
    <html>
      <head>
        <title>Library Card - ${card.member_name}</title>
        <style>
          body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #ffffff;
            padding: 32px;
          }
          .sheet {
            display: flex;
            justify-content: center;
            align-items: flex-start;
          }
          .card {
            width: 540px;
            border-radius: 24px;
            color: white;
            padding: 28px;
            background: linear-gradient(135deg, #10233f 0%, #1b3457 64%, #c59a3d 160%);
            box-sizing: border-box;
          }
          .top {
            display: flex;
            justify-content: space-between;
            gap: 16px;
          }
          .eyebrow {
            font-size: 11px;
            letter-spacing: 0.28em;
            text-transform: uppercase;
            color: #dbe4f0;
          }
          .name {
            margin-top: 14px;
            font-size: 28px;
            font-weight: 700;
          }
          .number {
            margin-top: 8px;
            font-size: 14px;
            color: #e2e8f0;
          }
          .avatar {
            width: 72px;
            height: 72px;
            border-radius: 18px;
            background: rgba(255,255,255,0.12);
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
            font-size: 28px;
          }
          .avatar img {
            width: 100%;
            height: 100%;
            object-fit: cover;
          }
          .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 14px;
            margin-top: 28px;
          }
          .cell {
            border-radius: 16px;
            background: rgba(255,255,255,0.08);
            padding: 14px;
          }
          .label {
            font-size: 11px;
            letter-spacing: 0.18em;
            text-transform: uppercase;
            color: #dbe4f0;
          }
          .value {
            margin-top: 8px;
            font-size: 14px;
            font-weight: 600;
          }
          @media print {
            body { padding: 0; }
            .sheet { padding: 24px; }
          }
        </style>
      </head>
      <body>
        <div class="sheet">
          <div class="card">
            <div class="top">
              <div>
                <div class="eyebrow">Library Membership Card</div>
                <div class="name">${escapeHtml(card.member_name)}</div>
                <div class="number">${escapeHtml(card.card_number)}</div>
              </div>
              <div class="avatar">
                ${card.avatar_url ? `<img src="${escapeHtml(card.avatar_url)}" alt="${escapeHtml(card.member_name)}" />` : "ID"}
              </div>
            </div>
            <div class="grid">
              <div class="cell"><div class="label">Student ID</div><div class="value">${escapeHtml(card.student_id || student.student_id || "Pending")}</div></div>
              <div class="cell"><div class="label">Department</div><div class="value">${escapeHtml(info.department)}</div></div>
              <div class="cell"><div class="label">Class</div><div class="value">${escapeHtml(info.className)}</div></div>
              <div class="cell"><div class="label">Phone</div><div class="value">${escapeHtml(card.phone || student.phone || "Not added")}</div></div>
              <div class="cell"><div class="label">Issued On</div><div class="value">${escapeHtml(formatDate(card.issued_on))}</div></div>
              <div class="cell"><div class="label">Valid Till</div><div class="value">${escapeHtml(formatDate(card.valid_till))}</div></div>
            </div>
          </div>
        </div>
        <script>
          window.onload = function () {
            window.print();
            window.onafterprint = function () { window.close(); };
          };
        </script>
      </body>
    </html>
  `;
  const iframe = document.createElement("iframe");
  iframe.style.position = "fixed";
  iframe.style.right = "0";
  iframe.style.bottom = "0";
  iframe.style.width = "0";
  iframe.style.height = "0";
  iframe.style.border = "0";
  iframe.setAttribute("aria-hidden", "true");
  document.body.appendChild(iframe);

  const frameWindow = iframe.contentWindow;
  const frameDocument = iframe.contentDocument;
  if (!frameWindow || !frameDocument) {
    iframe.remove();
    return;
  }

  iframe.onload = () => {
    frameWindow.focus();
    frameWindow.print();
    window.setTimeout(() => {
      iframe.remove();
    }, 1000);
  };

  frameDocument.open();
  frameDocument.write(html);
  frameDocument.close();
}

function downloadLibraryCardPdf(student: UserRosterItem) {
  const card = buildCardFromStudent(student);
  const info = splitStudentDepartment(student.department);
  const doc = new jsPDF({
    orientation: "landscape",
    unit: "mm",
    format: [86, 54],
  });

  doc.setFillColor(16, 35, 63);
  doc.roundedRect(0, 0, 86, 54, 5, 5, "F");

  doc.setFillColor(197, 154, 61);
  doc.roundedRect(60, -8, 40, 70, 10, 10, "F");

  doc.setFillColor(27, 52, 87);
  doc.roundedRect(0, 0, 86, 54, 5, 5, "F");

  doc.setTextColor(220, 228, 240);
  doc.setFont("helvetica", "bold");
  doc.setFontSize(7);
  doc.text("LIBRARY MEMBERSHIP CARD", 6, 8);

  doc.setTextColor(255, 255, 255);
  doc.setFontSize(14);
  doc.text(card.member_name, 6, 18, { maxWidth: 48 });

  doc.setFontSize(8);
  doc.setTextColor(226, 232, 240);
  doc.text(card.card_number, 6, 24);

  doc.setFillColor(255, 255, 255);
  doc.roundedRect(62, 8, 16, 16, 3, 3, "F");
  doc.setTextColor(16, 35, 63);
  doc.setFontSize(8);
  doc.text("ID", 68.5, 17, { align: "center" });

  doc.setTextColor(255, 255, 255);
  doc.setFontSize(6);
  drawPdfField(doc, "Student ID", card.student_id || student.student_id || "Pending", 6, 31);
  drawPdfField(doc, "Department", info.department, 32, 31);
  drawPdfField(doc, "Class", info.className, 6, 41);
  drawPdfField(doc, "Phone", card.phone || student.phone || "Not added", 32, 41);

  doc.setTextColor(220, 228, 240);
  doc.setFontSize(5.5);
  doc.text(`Issued On: ${formatDate(card.issued_on)}`, 6, 51);
  doc.text(`Valid Till: ${formatDate(card.valid_till)}`, 40, 51);

  const fileName = `${(card.member_name || "library-card").replace(/\s+/g, "-").toLowerCase()}-library-card.pdf`;
  doc.save(fileName);
}

function drawPdfField(doc: jsPDF, label: string, value: string, x: number, y: number) {
  doc.setTextColor(220, 228, 240);
  doc.setFont("helvetica", "bold");
  doc.setFontSize(5.4);
  doc.text(label.toUpperCase(), x, y);
  doc.setTextColor(255, 255, 255);
  doc.setFont("helvetica", "normal");
  doc.setFontSize(6.4);
  doc.text(value, x, y + 4, { maxWidth: 22 });
}

function splitStudentDepartment(value: string) {
  const [department, className] = value.split("/").map((item) => item.trim());
  return {
    department: department || "General",
    className: className || "Not set",
  };
}

function formatDate(value: string) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return date.toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" });
}

function escapeHtml(value: string) {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function getErrorMessage(error: unknown): string {
  if (typeof error === "object" && error && "response" in error) {
    const maybeError = error as { response?: { data?: { detail?: string } } };
    return maybeError.response?.data?.detail ?? "Request failed.";
  }
  return "Request failed.";
}
