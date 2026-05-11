import axios from "axios";
import { BookCollection, CatalogMeta, CreateStudentResponse, DashboardOverview, DuePayload, LoanPayload, LoginResponse, UserRosterPayload } from "../types";

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim() || "http://127.0.0.1:8000/api/v1";

const api = axios.create({
  baseURL: apiBaseUrl,
  timeout: 15000,
});

export function setAccessToken(token: string | null) {
  if (token) {
    api.defaults.headers.common.Authorization = `Bearer ${token}`;
  } else {
    delete api.defaults.headers.common.Authorization;
  }
}

export async function login(email: string, password: string): Promise<LoginResponse> {
  const response = await api.post<LoginResponse>("/auth/login", { email, password });
  return response.data;
}

export async function fetchProfile() {
  const response = await api.get("/auth/me");
  return response.data;
}

export async function fetchOverview(): Promise<DashboardOverview> {
  const response = await api.get<DashboardOverview>("/dashboard/overview");
  return response.data;
}

export async function fetchCatalogMeta(): Promise<CatalogMeta> {
  const response = await api.get<CatalogMeta>("/library/catalog-meta");
  return response.data;
}

export async function fetchBooks(query = ""): Promise<BookCollection> {
  const response = await api.get<BookCollection>("/books", { params: query ? { query } : undefined });
  return response.data;
}

export async function createBook(payload: Record<string, unknown>) {
  const response = await api.post("/books", payload);
  return response.data;
}

export async function updateBook(bookId: number, payload: Record<string, unknown>) {
  const response = await api.put(`/books/${bookId}`, payload);
  return response.data;
}

export async function toggleBookAvailability(bookId: number, available: boolean) {
  const response = await api.post(`/books/${bookId}/stock-availability`, { available });
  return response.data;
}

export async function fetchUsers(): Promise<UserRosterPayload> {
  const response = await api.get<UserRosterPayload>("/auth/users", { params: { role: "student" } });
  return response.data;
}

export async function createStudent(payload: {
  full_name: string;
  department: string;
  class_name: string;
  phone: string;
  email?: string;
  avatar_url?: string;
}): Promise<CreateStudentResponse> {
  const response = await api.post<CreateStudentResponse>("/auth/students", payload);
  return response.data;
}

export async function deleteStudent(studentId: number, adminPassword: string) {
  const response = await api.delete(`/auth/students/${studentId}`, { data: { admin_password: adminPassword } });
  return response.data;
}

export async function issueBookToStudent(studentId: number, bookId: number, note = "") {
  const response = await api.post("/library/issue-direct", { student_id: studentId, book_id: bookId, note });
  return response.data;
}

export async function returnBook(loanId: number, condition_notes = "Returned in good condition") {
  const response = await api.post("/library/return", { loan_id: loanId, condition_notes });
  return response.data;
}

export async function fetchLoans(): Promise<LoanPayload> {
  const response = await api.get<LoanPayload>("/library/loans");
  return response.data;
}

export async function fetchDues(): Promise<DuePayload> {
  const response = await api.get<DuePayload>("/library/dues");
  return response.data;
}
