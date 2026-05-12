export type ThemeMode = "light" | "dark";
export type CurrencyCode = "INR" | "USD" | "AED";
export type LanguageCode = "EN" | "HI" | "AR";
export type AppRoute =
  | "home"
  | "shop"
  | "product"
  | "cart"
  | "checkout"
  | "wishlist"
  | "dashboard"
  | "admin"
  | "tracking"
  | "about"
  | "contact"
  | "faq"
  | "privacy"
  | "terms"
  | "seller";

export type Category = {
  id: string;
  name: string;
  slug: string;
  description: string;
  accent: string;
};

export type Review = {
  id: string;
  author: string;
  role: string;
  rating: number;
  title: string;
  body: string;
  likes: number;
  verified: boolean;
  mediaType?: "image" | "video";
};

export type VariantGroup = {
  name: string;
  values: string[];
};

export type Product = {
  id: string;
  slug: string;
  name: string;
  brand: string;
  seller: string;
  shortDescription: string;
  description: string;
  category: string;
  subcategory: string;
  price: number;
  originalPrice: number;
  currency: CurrencyCode;
  rating: number;
  reviewCount: number;
  inventory: number;
  soldCount: number;
  tags: string[];
  colors: string[];
  sizes: string[];
  storage: string[];
  heroGradient: string;
  images: string[];
  variants: VariantGroup[];
  featured?: boolean;
  trending?: boolean;
  flashSaleEndsAt?: string;
};

export type OrderLine = {
  productId: string;
  name: string;
  quantity: number;
  unitPrice: number;
};

export type CartItem = {
  productId: string;
  quantity: number;
  selectedColor: string;
  selectedSize: string;
  selectedStorage: string;
  savedForLater?: boolean;
};

export type Address = {
  id: string;
  title: string;
  name: string;
  line1: string;
  city: string;
  state: string;
  postalCode: string;
  country: string;
  phone: string;
};

export type DashboardOrder = {
  id: string;
  status: "Processing" | "Packed" | "Shipped" | "Delivered";
  eta: string;
  total: number;
  items: number;
  paymentMethod: "Razorpay" | "Stripe" | "COD";
};

export type AdminOrder = DashboardOrder & {
  customerName: string;
  customerEmail: string;
  createdAt: string;
  addressLine: string;
  lines: OrderLine[];
};

export type UserProfile = {
  id: string;
  name: string;
  email: string;
  avatar: string;
  phone: string;
  rewardPoints: number;
  referralCode: string;
  verified: boolean;
  role: "customer" | "admin" | "seller";
};

export type SalesPoint = {
  month: string;
  revenue: number;
  orders: number;
};

export type TrafficPoint = {
  channel: string;
  value: number;
};

export type SellerMetric = {
  label: string;
  value: string;
  change: string;
};

export type Coupon = {
  code: string;
  label: string;
  discountPercent: number;
};

export type FAQItem = {
  id: string;
  question: string;
  answer: string;
};

export type NotificationItem = {
  id: string;
  message: string;
};

export type StoreState = {
  theme: ThemeMode;
  route: AppRoute;
  selectedProductId: string;
  cart: CartItem[];
  wishlist: string[];
  recentlyViewed: string[];
  user: UserProfile;
  addresses: Address[];
  orders: DashboardOrder[];
  currency: CurrencyCode;
  language: LanguageCode;
  couponCode: string;
  search: string;
};

export type CheckoutPayload = {
  paymentMethod: "Razorpay" | "Stripe" | "COD";
  addressId: string;
  couponCode?: string;
};

export type CheckoutResponse = {
  orderId: string;
  paymentStatus: "success" | "pending";
  redirectRoute: AppRoute;
};

export type DashboardBundle = {
  sales: SalesPoint[];
  traffic: TrafficPoint[];
  sellerMetrics: SellerMetric[];
};
