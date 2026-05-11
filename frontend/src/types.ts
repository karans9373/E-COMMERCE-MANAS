export type SessionUser = {
  id: number;
  email: string;
  full_name: string;
  role: string;
  department: string;
  student_id?: string | null;
  avatar_url?: string | null;
  preferred_language?: string;
};

export type CategoryOption = {
  id: number;
  name: string;
  description: string;
};

export type CatalogMeta = {
  genres: string[];
  authors: string[];
  categories: CategoryOption[];
  departments: string[];
  courses: string[];
};

export type BookItem = {
  id: number;
  title: string;
  subtitle: string | null;
  author: string;
  isbn: string;
  publisher: string;
  genre: string;
  rack_number: string;
  shelf_location: string;
  quantity: number;
  available_quantity: number;
  availability_status: string;
  stock_label: string;
  format: string;
  language: string;
  publication_year: number;
  pages: number;
  cover_image_url: string;
  description: string;
  tags: string[];
  average_rating: number;
  ratings_count: number;
  total_issues: number;
  popularity_score: number;
  ai_summary: string;
  category: string | null;
  barcode_value: string;
  qr_code_value: string;
  reservation_count: number;
  active_loans: number;
};

export type BookCollection = {
  results: BookItem[];
  ai_suggestions: string[];
  query: string;
  total: number;
};

export type LoginResponse = {
  access_token: string;
  token_type: string;
  user: SessionUser;
};

export type DashboardOverview = {
  brand: {
    name: string;
    tagline: string;
    institution: string;
  };
  user: {
    name: string;
    role: string;
    department: string;
  };
  stats: {
    total_books: number;
    total_titles: number;
    issued_books: number;
    returned_books: number;
    pending_fines: number;
    total_students: number;
    total_librarians: number;
    total_admins: number;
    pending_approvals: number;
    total_reservations: number;
    active_users: number;
    low_stock_books: number;
    unavailable_books: number;
  };
  status_breakdown: { name: string; value: number }[];
  popular_books: { title: string; issues: number; rating: number }[];
  operations: {
    seat_capacity: number;
    occupied_seats: number;
    digital_assets: number;
    today_visitors: number;
    reservation_queue: number;
    fine_per_day: number;
    issue_limit: number;
  };
  charts: {
    monthly_activity: { label: string; issues: number; returns: number }[];
    fine_collection: { label: string; amount: number }[];
    category_demand: { label: string; value: number }[];
  };
};

export type LoanItem = {
  id: number;
  book_id: number;
  book_title: string;
  book_cover: string;
  student_name: string;
  student_id: string | null;
  status: string;
  issue_date: string;
  due_date: string;
  returned_date: string | null;
  fine_amount: number;
  request_note: string;
  phone: string | null;
};

export type LoanPayload = {
  items: LoanItem[];
};

export type DueItem = {
  loan_id: number;
  student_name: string;
  student_id: string | null;
  phone: string | null;
  book_title: string;
  due_date: string;
  days_overdue: number;
  pending_rupees: number;
};

export type DuePayload = {
  items: DueItem[];
};

export type UserRosterItem = {
  id: number;
  full_name: string;
  email: string;
  role: string;
  department: string;
  student_id: string | null;
  phone: string | null;
  is_active: boolean;
  active_books: number;
  pending_dues: number;
  created_at: string;
  avatar_url?: string | null;
  library_card?: LibraryCard | null;
};

export type UserRosterPayload = {
  items: UserRosterItem[];
};

export type LibraryCard = {
  card_number: string;
  member_name: string;
  department: string;
  student_id?: string | null;
  phone?: string | null;
  email?: string | null;
  avatar_url?: string | null;
  status: string;
  issued_on: string;
  valid_till: string;
};

export type CreateStudentResponse = {
  message: string;
  student: UserRosterItem;
};
