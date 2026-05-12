import axios from "axios";
import { addresses, categories, coupons, dashboardBundle, dashboardOrders, faqs, notifications, products, profile, reviews } from "../data/mock";
import { CheckoutPayload, CheckoutResponse, DashboardBundle, Product, UserProfile } from "../types";

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim() || "http://127.0.0.1:5000/api";

const api = axios.create({
  baseURL: apiBaseUrl,
  timeout: 7000,
});

async function fallback<T>(value: T, delay = 250): Promise<T> {
  await new Promise((resolve) => window.setTimeout(resolve, delay));
  return value;
}

export async function fetchStorefront() {
  try {
    const response = await api.get("/storefront");
    return response.data;
  } catch {
    return fallback({
      categories,
      products,
      reviews,
      faqs,
      notifications,
      coupons,
    });
  }
}

export async function fetchDashboard(): Promise<DashboardBundle> {
  try {
    const response = await api.get("/dashboard");
    return response.data;
  } catch {
    return fallback(dashboardBundle);
  }
}

export async function loginWithPassword(email: string): Promise<UserProfile> {
  try {
    const response = await api.post("/auth/login", { email });
    return response.data.user;
  } catch {
    return fallback({ ...profile, email, role: "customer" });
  }
}

export async function googleLogin(): Promise<UserProfile> {
  try {
    const response = await api.post("/auth/google");
    return response.data.user;
  } catch {
    return fallback(profile);
  }
}

export async function requestOtp(email: string) {
  try {
    const response = await api.post("/auth/request-otp", { email });
    return response.data;
  } catch {
    return fallback({ message: "OTP sent to your inbox.", otp: "2026" });
  }
}

export async function verifyOtp() {
  return fallback({ success: true, message: "Email verified successfully." });
}

export async function fetchProfile() {
  return fallback(profile);
}

export async function fetchAddresses() {
  return fallback(addresses);
}

export async function fetchOrders() {
  return fallback(dashboardOrders);
}

export async function smartSearch(query: string): Promise<Product[]> {
  const normalized = query.toLowerCase();
  const result = products.filter((product) =>
    [product.name, product.brand, product.category, product.subcategory, ...product.tags].some((value) =>
      value.toLowerCase().includes(normalized),
    ),
  );
  return fallback(result.slice(0, 5), 120);
}

export async function createCheckout(payload: CheckoutPayload): Promise<CheckoutResponse> {
  try {
    const response = await api.post("/checkout", payload);
    return response.data;
  } catch {
    return fallback({
      orderId: `OR-${Math.floor(20000 + Math.random() * 9000)}`,
      paymentStatus: payload.paymentMethod === "COD" ? "pending" : "success",
      redirectRoute: "tracking",
    });
  }
}

export async function createPaymentIntent(provider: "razorpay" | "stripe") {
  try {
    const response = await api.post(`/payments/${provider}`);
    return response.data;
  } catch {
    return fallback({
      provider,
      key: provider === "razorpay" ? "rzp_test_placeholder" : "pk_test_placeholder",
      status: "configured-for-demo",
    });
  }
}
