import {
  AlertTriangle,
  BookCopy,
  BookOpenCheck,
  BookPlus,
  BookUp,
  ChartColumn,
  CreditCard,
  LibraryBig,
  LogOut,
  MoonStar,
  Search,
  ShieldCheck,
  SunMedium,
  Trash2,
  UserPlus,
  Users,
} from "lucide-react";
import { FormEvent, useEffect, useMemo, useState } from "react";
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
import { BookItem, CatalogMeta, DashboardOverview, DueItem, LoanItem, SessionUser, UserRosterItem } from "./types";

type ThemeMode = "light" | "dark";
type WorkspaceSection = "overview" | "inventory" | "students" | "issue-desk" | "dues" | "analytics";

const libraryVideo = "/media/library/custom-hero.mp4";
const galleryImages = [
  "/media/library/library-01.jpg",
  "/media/library/library-02.jpg",
  "/media/library/library-03.jpg",
  "/media/library/library-04.jpg",
  "/media/library/library-05.jpg",
  "/media/library/library-06.jpg",
  "/media/library/library-07.jpg",
  "/media/library/library-08.jpg",
];
const featureHighlights = [
  "Admin dashboard with separate sections for overview, inventory, students, issue desk, dues, and analytics.",
  "Direct book issue workflow with live stock deduction, 3-book limit, and student lookup by name, class, and phone.",
  "Stock supervision with quantity, shelf location, and one-click available / not available control.",
  "Automatic overdue calculation after 7 days with Rs 20 per day fine and a dues register for follow-up.",
];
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
}> = [
  { id: "overview", label: "Overview", icon: LibraryBig, hint: "Daily summary" },
  { id: "inventory", label: "Inventory", icon: BookCopy, hint: "Books and stock" },
  { id: "students", label: "Students", icon: Users, hint: "Register and manage" },
  { id: "issue-desk", label: "Issue Desk", icon: BookPlus, hint: "Search student and issue" },
  { id: "dues", label: "Dues", icon: CreditCard, hint: "Loans and fines" },
  { id: "analytics", label: "Analytics", icon: ChartColumn, hint: "Usage and demand" },
];

export default function App() {
  const [theme, setTheme] = useState<ThemeMode>("light");
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("library_token"));
  const [activeSection, setActiveSection] = useState<WorkspaceSection>("overview");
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

  useEffect(() => {
    document.documentElement.dataset.theme = theme === "dark" ? "dark" : "light";
  }, [theme]);

  useEffect(() => {
    void loadMeta();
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
    filteredStudents.find((student) => student.id === selectedStudentId) ??
    students.find((student) => student.id === selectedStudentId) ??
    filteredStudents[0] ??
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
    if (filteredStudents.length === 0) {
      setSelectedStudentId(null);
      return;
    }
    if (!selectedStudentId || !filteredStudents.some((student) => student.id === selectedStudentId)) {
      setSelectedStudentId(filteredStudents[0].id);
    }
  }, [filteredStudents, selectedStudentId]);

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
    } catch (error) {
      setMessage(getErrorMessage(error));
      setToken(null);
    } finally {
      setBusy(false);
    }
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
      setActiveSection("overview");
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
      const result = await createStudent(studentForm);
      setMessage(`${result.message} ID: ${result.student.student_id}`);
      setStudentForm({
        full_name: "",
        department: "School Library",
        class_name: "Class 8",
        phone: "",
        email: "",
        avatar_url: "",
      });
      setActiveSection("students");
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
      await refreshAll();
    } catch (error) {
      setMessage(getErrorMessage(error));
    }
  }

  function startEditBook(book: BookItem) {
    setSelectedBookId(book.id);
    setActiveSection("inventory");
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

  return (
    <div className="shell">
      <header className="sticky top-0 z-50 border-b backdrop-blur-xl" style={{ borderColor: "var(--line)", background: "color-mix(in srgb, var(--surface) 88%, transparent)" }}>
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
          <div className="grid gap-8">
            <section className="overflow-hidden rounded-[36px] border" style={{ borderColor: "var(--line)", background: "var(--surface)" }}>
              <div className="grid lg:grid-cols-[1.15fr_0.85fr]">
                <div className="relative min-h-[420px] overflow-hidden">
                  <video className="absolute inset-0 h-full w-full object-cover" autoPlay muted loop playsInline preload="auto" poster="/media/library/library-01.jpg">
                    <source src={libraryVideo} type="video/mp4" />
                  </video>
                  <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(8,17,31,0.92)_0%,rgba(8,17,31,0.82)_44%,rgba(8,17,31,0.56)_100%)] backdrop-blur-[2px]" />
                  <div className="relative z-10 flex h-full flex-col justify-between p-8 text-white lg:p-10">
                    <div>
                      <div className="section-eyebrow text-[var(--accent)]">Indian Library Admin System</div>
                      <h1 className="mt-4 max-w-2xl text-4xl font-semibold leading-tight lg:text-5xl">
                        Professional librarian workspace for books, stock, students, issue desk, and dues follow-up.
                      </h1>
                      <p className="mt-5 max-w-2xl text-sm leading-7 text-slate-200 lg:text-base">
                        Built for schools, colleges, and private libraries where the admin needs clear stock visibility, student records, direct issue control, and reliable overdue tracking.
                      </p>
                    </div>
                    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                      <div className="rounded-[24px] border border-white/10 bg-white/10 p-4 backdrop-blur">
                        <div className="text-xs uppercase tracking-[0.18em] text-slate-200">Catalog</div>
                        <div className="mt-2 text-2xl font-semibold">{overview?.stats.total_books || 560}+</div>
                        <div className="mt-1 text-xs text-slate-300">Books with cover images</div>
                      </div>
                      <div className="rounded-[24px] border border-white/10 bg-white/10 p-4 backdrop-blur">
                        <div className="text-xs uppercase tracking-[0.18em] text-slate-200">Stock</div>
                        <div className="mt-2 text-2xl font-semibold">Live</div>
                        <div className="mt-1 text-xs text-slate-300">Available / not available toggle</div>
                      </div>
                      <div className="rounded-[24px] border border-white/10 bg-white/10 p-4 backdrop-blur">
                        <div className="text-xs uppercase tracking-[0.18em] text-slate-200">Fine Rule</div>
                        <div className="mt-2 text-2xl font-semibold">Rs 20</div>
                        <div className="mt-1 text-xs text-slate-300">Per day after 7 days</div>
                      </div>
                      <div className="rounded-[24px] border border-white/10 bg-white/10 p-4 backdrop-blur">
                        <div className="text-xs uppercase tracking-[0.18em] text-slate-200">Issue Limit</div>
                        <div className="mt-2 text-2xl font-semibold">3</div>
                        <div className="mt-1 text-xs text-slate-300">Books per student</div>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="p-6 lg:p-8">
                  <Panel className="h-full">
                    <SectionHeading
                      eyebrow="Admin Login"
                      title="Sign in to the librarian dashboard"
                      subtitle="Student login has been removed from the main interface. This screen is focused only on librarian and admin control."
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
                      Separate post-login sections are now built for overview, inventory, students, issue desk, dues, and analytics.
                    </div>
                  </Panel>
                </div>
              </div>
            </section>

            <section className="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
              <Panel>
                <SectionHeading
                  eyebrow="Key Features"
                  title="What this website does for a real librarian"
                  subtitle="The flow is now centered around how books are managed in a school or college library."
                />
                <div className="mt-6 grid gap-4">
                  {featureHighlights.map((item) => (
                    <div key={item} className="rounded-[22px] border p-4 text-sm leading-7 text-[var(--muted)]" style={{ borderColor: "var(--line)" }}>
                      {item}
                    </div>
                  ))}
                </div>
              </Panel>

              <Panel>
                <SectionHeading
                  eyebrow="Library Gallery"
                  title="Quiet reading spaces and library atmosphere"
                  subtitle="A stronger first impression with a calm study-focused visual style."
                />
                <div className="mt-6 grid gap-4 sm:grid-cols-2">
                  {galleryImages.map((image, index) => (
                    <div key={image} className="overflow-hidden rounded-[24px] border" style={{ borderColor: "var(--line)" }}>
                      <img src={image} alt={`Library gallery ${index + 1}`} className="h-48 w-full object-cover" />
                    </div>
                  ))}
                </div>
              </Panel>
            </section>
          </div>
        ) : (
          <div className="grid gap-6">
            <section className="overflow-hidden rounded-[32px] border" style={{ borderColor: "var(--line)", background: "var(--surface)" }}>
              <div className="grid lg:grid-cols-[1.1fr_0.9fr]">
                <div className="relative min-h-[300px] overflow-hidden">
                  <video className="absolute inset-0 h-full w-full object-cover" autoPlay muted loop playsInline preload="auto" poster="/media/library/library-01.jpg">
                    <source src={libraryVideo} type="video/mp4" />
                  </video>
                  <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(8,17,31,0.94)_0%,rgba(8,17,31,0.82)_50%,rgba(8,17,31,0.58)_100%)] backdrop-blur-[2px]" />
                  <div className="relative z-10 flex h-full flex-col justify-between p-8 text-white">
                    <div>
                      <div className="section-eyebrow text-[var(--accent)]">Librarian Workspace</div>
                      <h1 className="mt-4 max-w-2xl text-3xl font-semibold leading-tight lg:text-4xl">
                        Separate sections for stock monitoring, student records, issue desk operations, and dues recovery.
                      </h1>
                      <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-200">
                        Search a student, check class and phone details, issue a book, and keep inventory accurate without hunting through a messy single page.
                      </p>
                    </div>
                    <div className="mt-6 flex flex-wrap gap-3">
                      <Badge>{user?.full_name || "Admin"}</Badge>
                      <Badge>{user?.role || "admin"}</Badge>
                      <Badge>{overview?.brand.institution || "Campus Library"}</Badge>
                    </div>
                  </div>
                </div>

                <div className="p-6 lg:p-8">
                  <div className="grid gap-4 sm:grid-cols-2">
                    <div className="rounded-[24px] border p-4" style={{ borderColor: "var(--line)" }}>
                      <div className="text-xs uppercase tracking-[0.18em] text-[var(--muted)]">Today</div>
                      <div className="mt-2 text-3xl font-semibold text-[var(--text)]">{overview?.operations.today_visitors || 0}</div>
                      <div className="mt-1 text-sm text-[var(--muted)]">Library visitors recorded</div>
                    </div>
                    <div className="rounded-[24px] border p-4" style={{ borderColor: "var(--line)" }}>
                      <div className="text-xs uppercase tracking-[0.18em] text-[var(--muted)]">Seats</div>
                      <div className="mt-2 text-3xl font-semibold text-[var(--text)]">
                        {overview?.operations.occupied_seats || 0}/{overview?.operations.seat_capacity || 0}
                      </div>
                      <div className="mt-1 text-sm text-[var(--muted)]">Occupied reading seats</div>
                    </div>
                    <div className="rounded-[24px] border p-4" style={{ borderColor: "var(--line)" }}>
                      <div className="text-xs uppercase tracking-[0.18em] text-[var(--muted)]">Reservation Queue</div>
                      <div className="mt-2 text-3xl font-semibold text-[var(--text)]">{overview?.operations.reservation_queue || 0}</div>
                      <div className="mt-1 text-sm text-[var(--muted)]">Books waiting in queue</div>
                    </div>
                    <div className="rounded-[24px] border p-4" style={{ borderColor: "var(--line)" }}>
                      <div className="text-xs uppercase tracking-[0.18em] text-[var(--muted)]">Fine Rule</div>
                      <div className="mt-2 text-3xl font-semibold text-[var(--text)]">Rs {overview?.operations.fine_per_day || 20}</div>
                      <div className="mt-1 text-sm text-[var(--muted)]">Per day after 7 days</div>
                    </div>
                  </div>
                </div>
              </div>
            </section>

            <div className="rounded-[24px] border px-4 py-3 text-sm" style={{ borderColor: "var(--line)", background: "var(--surface)" }}>
              {message}
            </div>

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
                  <p className="section-eyebrow">Workspace Sections</p>
                  <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">Use one area at a time instead of one long messy dashboard</h2>
                </div>
                <Badge>{workspaceSections.find((section) => section.id === activeSection)?.hint}</Badge>
              </div>
              <div className="mt-6 grid gap-3 md:grid-cols-3 xl:grid-cols-6">
                {workspaceSections.map((section) => {
                  const Icon = section.icon;
                  const active = section.id === activeSection;
                  return (
                    <button
                      key={section.id}
                      type="button"
                      className={`workspace-tab ${active ? "workspace-tab-active" : ""}`}
                      onClick={() => setActiveSection(section.id)}
                    >
                      <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-[var(--accent-soft)] text-[var(--accent)]">
                        <Icon size={18} />
                      </div>
                      <div className="mt-4 text-left">
                        <div className="text-sm font-semibold text-[var(--text)]">{section.label}</div>
                        <div className="mt-1 text-xs text-[var(--muted)]">{section.hint}</div>
                      </div>
                    </button>
                  );
                })}
              </div>
            </section>

            {activeSection === "overview" ? (
              <div className="grid gap-6 xl:grid-cols-[1fr_1fr]">
                <Panel>
                  <SectionHeading
                    eyebrow="Workspace Summary"
                    title="What this system includes"
                    subtitle="Everything important for a real school or college librarian is grouped clearly so daily work stays fast."
                  />
                  <div className="mt-6 grid gap-4">
                    {featureHighlights.map((item) => (
                      <div key={item} className="rounded-[22px] border p-4 text-sm leading-7 text-[var(--muted)]" style={{ borderColor: "var(--line)" }}>
                        {item}
                      </div>
                    ))}
                  </div>
                </Panel>

                <Panel>
                  <SectionHeading
                    eyebrow="Library Gallery"
                    title="Visual library atmosphere"
                    subtitle="Quiet reading scenes in the background and a calmer gallery for a stronger first look."
                  />
                  <div className="mt-6 grid gap-4 sm:grid-cols-2">
                    {galleryImages.map((image, index) => (
                      <div key={image} className="overflow-hidden rounded-[24px] border" style={{ borderColor: "var(--line)" }}>
                        <img src={image} alt={`Library gallery ${index + 1}`} className="h-48 w-full object-cover" />
                      </div>
                    ))}
                  </div>
                </Panel>
              </div>
            ) : null}

            {activeSection === "inventory" ? (
              <div className="grid gap-6 xl:grid-cols-[1.05fr_0.95fr]">
                <Panel>
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="section-eyebrow">Inventory Search</p>
                      <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">All books and stock control</h2>
                    </div>
                    <Badge>{books.length} shown</Badge>
                  </div>
                  <form className="mt-6 flex gap-3" onSubmit={handleSearch}>
                    <input value={searchQuery} onChange={(event) => setSearchQuery(event.target.value)} placeholder="Search by title, author, genre, ISBN" />
                    <Button type="submit">
                      <Search size={16} />
                      Search
                    </Button>
                  </form>
                  <div className="mt-6 max-h-[620px] overflow-auto">
                    <div className="grid gap-4 lg:grid-cols-2">
                      {books.slice(0, 40).map((book) => (
                        <div key={book.id} className="rounded-[24px] border p-4" style={{ borderColor: "var(--line)" }}>
                          <div className="flex gap-4">
                            <img src={book.cover_image_url} alt={book.title} className="h-28 w-20 rounded-2xl object-cover" />
                            <div className="min-w-0 flex-1">
                              <div className="flex items-start justify-between gap-2">
                                <div>
                                  <h3 className="line-clamp-2 text-base font-semibold text-[var(--text)]">{book.title}</h3>
                                  <p className="mt-1 text-xs text-[var(--muted)]">{book.author}</p>
                                </div>
                                <Badge>{book.available_quantity > 0 ? "Available" : "Not available"}</Badge>
                              </div>
                              <div className="mt-3 text-xs text-[var(--muted)]">Stock {book.stock_label}</div>
                              <div className="mt-1 text-xs text-[var(--muted)]">Shelf {book.shelf_location}</div>
                              <div className="mt-1 text-xs text-[var(--muted)]">ISBN {book.isbn}</div>
                              <div className="mt-3 flex flex-wrap gap-2">
                                <button className="btn-ghost" type="button" onClick={() => startEditBook(book)}>
                                  Edit
                                </button>
                                {book.available_quantity > 0 ? (
                                  <button className="btn-ghost" type="button" onClick={() => handleToggleAvailability(book, false)}>
                                    Mark not available
                                  </button>
                                ) : (
                                  <button className="btn-ghost" type="button" onClick={() => handleToggleAvailability(book, true)}>
                                    Mark available
                                  </button>
                                )}
                              </div>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </Panel>

                <Panel>
                  <SectionHeading
                    eyebrow="Book Entry"
                    title={selectedBookId ? "Edit book details" : "Add a new library book"}
                    subtitle="Use this for stock corrections, new arrivals, quantity updates, or shelf reassignment."
                  />
                  <form className="mt-6 grid gap-4" onSubmit={handleSaveBook}>
                    <Field label="Title">
                      <input value={bookForm.title} onChange={(event) => setBookForm({ ...bookForm, title: event.target.value })} />
                    </Field>
                    <div className="grid gap-4 sm:grid-cols-2">
                      <Field label="Author">
                        <input value={bookForm.author} onChange={(event) => setBookForm({ ...bookForm, author: event.target.value })} />
                      </Field>
                      <Field label="ISBN">
                        <input value={bookForm.isbn} onChange={(event) => setBookForm({ ...bookForm, isbn: event.target.value })} />
                      </Field>
                    </div>
                    <div className="grid gap-4 sm:grid-cols-2">
                      <Field label="Publisher">
                        <input value={bookForm.publisher} onChange={(event) => setBookForm({ ...bookForm, publisher: event.target.value })} />
                      </Field>
                      <Field label="Genre">
                        <input value={bookForm.genre} onChange={(event) => setBookForm({ ...bookForm, genre: event.target.value })} />
                      </Field>
                    </div>
                    <div className="grid gap-4 sm:grid-cols-2">
                      <Field label="Category">
                        <select value={bookForm.category_id} onChange={(event) => setBookForm({ ...bookForm, category_id: Number(event.target.value) })}>
                          {catalogMeta.categories.map((category) => (
                            <option key={category.id} value={category.id}>
                              {category.name}
                            </option>
                          ))}
                        </select>
                      </Field>
                      <Field label="Shelf">
                        <input value={bookForm.rack_number} onChange={(event) => setBookForm({ ...bookForm, rack_number: event.target.value })} />
                      </Field>
                    </div>
                    <div className="grid gap-4 sm:grid-cols-2">
                      <Field label="Quantity">
                        <input type="number" value={bookForm.quantity} onChange={(event) => setBookForm({ ...bookForm, quantity: Number(event.target.value) })} />
                      </Field>
                      <Field label="Available quantity">
                        <input type="number" value={bookForm.available_quantity} onChange={(event) => setBookForm({ ...bookForm, available_quantity: Number(event.target.value) })} />
                      </Field>
                    </div>
                    <Field label="Cover image URL">
                      <input value={bookForm.cover_image_url} onChange={(event) => setBookForm({ ...bookForm, cover_image_url: event.target.value })} />
                    </Field>
                    <Field label="Description">
                      <textarea rows={4} value={bookForm.description} onChange={(event) => setBookForm({ ...bookForm, description: event.target.value })} />
                    </Field>
                    <div className="grid gap-4 sm:grid-cols-2">
                      <Field label="Tags">
                        <input value={bookForm.tags} onChange={(event) => setBookForm({ ...bookForm, tags: event.target.value })} />
                      </Field>
                      <Field label="AI summary">
                        <input value={bookForm.ai_summary} onChange={(event) => setBookForm({ ...bookForm, ai_summary: event.target.value })} />
                      </Field>
                    </div>
                    <div className="flex flex-wrap gap-3">
                      <Button type="submit">{selectedBookId ? "Update book" : "Add book"}</Button>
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
                        Reset
                      </Button>
                    </div>
                  </form>
                </Panel>
              </div>
            ) : null}

            {activeSection === "students" ? (
              <div className="grid gap-6 xl:grid-cols-[0.92fr_1.08fr]">
                <Panel>
                  <SectionHeading
                    eyebrow="Student Register"
                    title="Add and manage registered students"
                    subtitle="Use this section for fresh entries, safe deletion, and quick review of class, phone, and active books."
                  />
                  <form className="mt-6 grid gap-4" onSubmit={handleCreateStudent}>
                    <Field label="Student name">
                      <input value={studentForm.full_name} onChange={(event) => setStudentForm({ ...studentForm, full_name: event.target.value })} />
                    </Field>
                    <div className="grid gap-4 sm:grid-cols-2">
                      <Field label="Department / Section">
                        <input value={studentForm.department} onChange={(event) => setStudentForm({ ...studentForm, department: event.target.value })} />
                      </Field>
                      <Field label="Class">
                        <input value={studentForm.class_name} onChange={(event) => setStudentForm({ ...studentForm, class_name: event.target.value })} />
                      </Field>
                    </div>
                    <div className="grid gap-4 sm:grid-cols-2">
                      <Field label="Phone">
                        <input value={studentForm.phone} onChange={(event) => setStudentForm({ ...studentForm, phone: event.target.value })} />
                      </Field>
                      <Field label="Email (optional)">
                        <input value={studentForm.email} onChange={(event) => setStudentForm({ ...studentForm, email: event.target.value })} />
                      </Field>
                    </div>
                    <Button type="submit">
                      <UserPlus size={16} />
                      Add student
                    </Button>
                  </form>
                </Panel>

                <Panel>
                  <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                    <div>
                      <p className="section-eyebrow">Registered Students</p>
                      <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">Student records with safe delete control</h2>
                    </div>
                    <Badge>{students.length} students</Badge>
                  </div>
                  <div className="mt-6">
                    <input
                      value={studentSearch}
                      onChange={(event) => setStudentSearch(event.target.value)}
                      placeholder="Search by student name, ID, phone, or class"
                    />
                  </div>
                  <div className="mt-6 max-h-[700px] overflow-auto">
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
                              <div className="grid gap-3 xl:w-[380px]">
                                <Button type="button" variant="secondary" onClick={() => {
                                  setSelectedStudentId(student.id);
                                  setStudentSearch(student.full_name);
                                  setActiveSection("issue-desk");
                                }}>
                                  <BookOpenCheck size={16} />
                                  Open issue desk
                                </Button>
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
            ) : null}

            {activeSection === "issue-desk" ? (
              <div className="grid gap-6 xl:grid-cols-[0.88fr_1.12fr]">
                <Panel>
                  <SectionHeading
                    eyebrow="Student Finder"
                    title="Search a student and open issue controls"
                    subtitle="Type a student name, ID, class, or phone number. Their details appear here before issuing the book."
                  />
                  <div className="mt-6">
                    <input
                      value={studentSearch}
                      onChange={(event) => setStudentSearch(event.target.value)}
                      placeholder="Search student by name, ID, phone, or class"
                    />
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
            ) : null}

            {activeSection === "dues" ? (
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
                    <Badge>Rs {overview?.operations.fine_per_day || 20}/day</Badge>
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
            ) : null}

            {activeSection === "analytics" ? (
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
            ) : null}
          </div>
        )}
      </main>
    </div>
  );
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

function getErrorMessage(error: unknown): string {
  if (typeof error === "object" && error && "response" in error) {
    const maybeError = error as { response?: { data?: { detail?: string } } };
    return maybeError.response?.data?.detail ?? "Request failed.";
  }
  return "Request failed.";
}
