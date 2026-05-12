import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Heart,
  LogOut,
  Menu,
  Minus,
  MoonStar,
  Package,
  Plus,
  Printer,
  Search,
  ShieldCheck,
  ShoppingBag,
  Sparkles,
  Star,
  SunMedium,
  Truck,
  Upload,
  User,
  UserRoundPlus,
  X,
} from "lucide-react";
import { AnimatePresence, motion } from "framer-motion";
import { ChangeEvent, FormEvent, useDeferredValue, useEffect, useMemo, useState } from "react";
import jsPDF from "jspdf";
import { Badge, EmptyState, FieldShell, GlassPanel, HoverCard, PrimaryButton, SecondaryButton, SectionTitle } from "./components/ui";
import { useStore } from "./context/StoreContext";
import { addresses, categories, dashboardOrders, notifications, products as seedProducts, profile, reviews } from "./data/mock";
import { AdminOrder, AppRoute, Product } from "./types";

const routeLabels: Record<AppRoute, string> = {
  home: "Store",
  shop: "Shop",
  product: "Product",
  cart: "Cart",
  checkout: "Checkout",
  wishlist: "Wishlist",
  dashboard: "My Account",
  admin: "Admin Panel",
  tracking: "Tracking",
  about: "About",
  contact: "Contact",
  faq: "FAQ",
  privacy: "Privacy",
  terms: "Terms",
  seller: "Seller",
};

type AuthMode = "login" | "signup";

export default function App() {
  const { state, dispatch } = useStore();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState("All");
  const [toast, setToast] = useState("Login first, then browse the store, order, track, and manage everything smoothly.");
  const [quickViewId, setQuickViewId] = useState<string | null>(null);
  const [catalog, setCatalog] = useState<Product[]>(seedProducts);
  const [orders, setOrders] = useState<AdminOrder[]>(dashboardOrders);
  const [customerAuthMode, setCustomerAuthMode] = useState<AuthMode>("login");
  const [adminAuthMode, setAdminAuthMode] = useState<AuthMode>("login");
  const [customerSession, setCustomerSession] = useState<{ loggedIn: boolean; name: string; email: string }>({
    loggedIn: false,
    name: profile.name,
    email: profile.email,
  });
  const [adminSession, setAdminSession] = useState<{ loggedIn: boolean; email: string }>({
    loggedIn: false,
    email: "admin@ecommerce.com",
  });
  const [customerForm, setCustomerForm] = useState({
    name: "Guest Customer",
    email: "hello@ecommerce.com",
    password: "Customer@123",
  });
  const [adminForm, setAdminForm] = useState({
    email: "admin@ecommerce.com",
    password: "Admin@123",
  });
  const [addProductForm, setAddProductForm] = useState({
    name: "",
    brand: "",
    seller: "Admin Store",
    category: categories[0].name,
    subcategory: "",
    price: "",
    inventory: "",
    imageUrl: "",
    imageFilePreview: "",
  });

  const deferredSearch = useDeferredValue(state.search);

  const featuredProducts = useMemo(() => catalog.filter((product) => product.featured).slice(0, 4), [catalog]);
  const selectedProduct = useMemo(() => catalog.find((product) => product.id === state.selectedProductId) ?? catalog[0], [catalog, state.selectedProductId]);
  const filteredProducts = useMemo(() => {
    const query = deferredSearch.trim().toLowerCase();
    return catalog.filter((product) => {
      const categoryMatch = selectedCategory === "All" || product.category === selectedCategory;
      const searchMatch =
        !query ||
        [product.name, product.brand, product.category, product.subcategory, ...product.tags].some((value) =>
          value.toLowerCase().includes(query),
        );
      return categoryMatch && searchMatch;
    });
  }, [catalog, deferredSearch, selectedCategory]);
  const cartProducts = useMemo(
    () =>
      state.cart.map((item) => ({
        ...item,
        product: catalog.find((product) => product.id === item.productId) ?? catalog[0],
      })),
    [catalog, state.cart],
  );
  const wishlistProducts = useMemo(() => catalog.filter((product) => state.wishlist.includes(product.id)), [catalog, state.wishlist]);
  const customerOrders = useMemo(
    () => orders.filter((order) => order.customerEmail.toLowerCase() === customerSession.email.toLowerCase()),
    [customerSession.email, orders],
  );

  const subtotal = cartProducts.reduce((sum, item) => sum + item.product.price * item.quantity, 0);
  const shipping = subtotal > 50000 ? 0 : 990;
  const total = subtotal + shipping;

  useEffect(() => {
    document.documentElement.dataset.theme = state.theme;
    document.title = customerSession.loggedIn ? `e commerce | ${routeLabels[state.route]}` : "e commerce | Login";
  }, [customerSession.loggedIn, state.route, state.theme]);

  useEffect(() => {
    const timer = window.setTimeout(() => setLoading(false), 700);
    return () => window.clearTimeout(timer);
  }, []);

  useEffect(() => {
    const ticker = window.setInterval(() => {
      setToast(notifications[Math.floor(Math.random() * notifications.length)].message);
    }, 4200);
    return () => window.clearInterval(ticker);
  }, []);

  function navigate(route: AppRoute) {
    dispatch({ type: "navigate", payload: route });
    setMobileOpen(false);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function guardCustomerAction(action: () => void) {
    if (!customerSession.loggedIn) {
      setToast("Please login or sign up first to continue shopping.");
      navigate("dashboard");
      return;
    }
    action();
  }

  function openProduct(productId: string) {
    dispatch({ type: "select-product", payload: productId });
  }

  function addToCart(product: Product) {
    guardCustomerAction(() => {
      dispatch({
        type: "add-to-cart",
        payload: {
          productId: product.id,
          quantity: 1,
          selectedColor: product.colors[0] || "Default",
          selectedSize: product.sizes[0] || "Standard",
          selectedStorage: product.storage[0] || "N/A",
        },
      });
      setToast(`${product.name} added to cart.`);
    });
  }

  function handleCustomerAuth(event: FormEvent) {
    event.preventDefault();
    setCustomerSession({
      loggedIn: true,
      name: customerForm.name,
      email: customerForm.email,
    });
    navigate("home");
    setToast(customerAuthMode === "login" ? "Customer login successful." : "Signup successful. Welcome to the store.");
  }

  function handleAdminAuth(event: FormEvent) {
    event.preventDefault();
    setAdminSession({
      loggedIn: true,
      email: adminForm.email,
    });
    navigate("admin");
    setToast(adminAuthMode === "login" ? "Admin login successful." : "Admin account created.");
  }

  function handleCheckout() {
    guardCustomerAction(() => {
      if (!cartProducts.length) {
        setToast("Your cart is empty.");
        return;
      }
      const order: AdminOrder = {
        id: `OR-${Math.floor(30000 + Math.random() * 60000)}`,
        status: "Processing",
        eta: "Preparing for dispatch",
        total,
        items: cartProducts.length,
        paymentMethod: "Razorpay",
        customerName: customerSession.name,
        customerEmail: customerSession.email,
        createdAt: new Date().toISOString(),
        addressLine: `${addresses[0].line1}, ${addresses[0].city}, ${addresses[0].state}`,
        lines: cartProducts.map((item) => ({
          productId: item.product.id,
          name: item.product.name,
          quantity: item.quantity,
          unitPrice: item.product.price,
        })),
      };
      setOrders((current) => [order, ...current]);
      dispatch({ type: "clear-cart" });
      navigate("tracking");
      setToast(`Order ${order.id} placed successfully.`);
    });
  }

  function updateOrderStatus(orderId: string, status: AdminOrder["status"]) {
    setOrders((current) =>
      current.map((order) =>
        order.id === orderId
          ? {
              ...order,
              status,
              eta:
                status === "Delivered"
                  ? "Delivered successfully"
                  : status === "Shipped"
                    ? "Out for delivery soon"
                    : status === "Packed"
                      ? "Packed and ready"
                      : "Preparing for dispatch",
            }
          : order,
      ),
    );
    setToast(`Order ${orderId} updated to ${status}.`);
  }

  function printOrder(order: AdminOrder) {
    const doc = new jsPDF();
    doc.setFontSize(20);
    doc.text("e commerce Order Receipt", 20, 24);
    doc.setFontSize(11);
    doc.text(`Order ID: ${order.id}`, 20, 40);
    doc.text(`Customer: ${order.customerName}`, 20, 48);
    doc.text(`Email: ${order.customerEmail}`, 20, 56);
    doc.text(`Status: ${order.status}`, 20, 64);
    doc.text(`Address: ${order.addressLine}`, 20, 72, { maxWidth: 170 });
    let y = 88;
    order.lines.forEach((line) => {
      doc.text(`${line.name} x${line.quantity} - Rs ${line.unitPrice.toLocaleString("en-IN")}`, 20, y, { maxWidth: 170 });
      y += 8;
    });
    doc.text(`Total: Rs ${order.total.toLocaleString("en-IN")}`, 20, y + 10);
    doc.save(`${order.id}-receipt.pdf`);
    setToast(`Printed receipt for ${order.id}.`);
  }

  function onLocalImageSelect(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }
    const preview = URL.createObjectURL(file);
    setAddProductForm((current) => ({ ...current, imageFilePreview: preview }));
    setToast("Local product image selected.");
  }

  function handleAddProduct(event: FormEvent) {
    event.preventDefault();
    if (!adminSession.loggedIn) {
      setToast("Please login as admin first.");
      navigate("admin");
      return;
    }
    if (!addProductForm.name || !addProductForm.brand || !addProductForm.price) {
      setToast("Please fill the product name, brand, and price.");
      return;
    }
    const image = addProductForm.imageFilePreview || addProductForm.imageUrl || seedProducts[0].images[0];
    const newProduct: Product = {
      id: `p${catalog.length + 1}`,
      slug: addProductForm.name.toLowerCase().replace(/[^a-z0-9]+/g, "-"),
      name: addProductForm.name,
      brand: addProductForm.brand,
      seller: addProductForm.seller,
      shortDescription: `${addProductForm.category} product added from admin panel.`,
      description: `${addProductForm.name} is a premium product added by admin with custom category, pricing, and image support.`,
      category: addProductForm.category,
      subcategory: addProductForm.subcategory || "General",
      price: Number(addProductForm.price),
      originalPrice: Math.round(Number(addProductForm.price) * 1.15),
      currency: "INR",
      rating: 4.6,
      reviewCount: 0,
      inventory: Number(addProductForm.inventory || 10),
      soldCount: 0,
      tags: [addProductForm.category, "New"],
      colors: ["Default"],
      sizes: ["Standard"],
      storage: ["N/A"],
      heroGradient: "from-slate-950 via-blue-900 to-cyan-500/20",
      images: [image, image],
      variants: [{ name: "Default", values: ["Standard"] }],
      featured: true,
    };
    setCatalog((current) => [newProduct, ...current]);
    setAddProductForm({
      name: "",
      brand: "",
      seller: "Admin Store",
      category: categories[0].name,
      subcategory: "",
      price: "",
      inventory: "",
      imageUrl: "",
      imageFilePreview: "",
    });
    setToast(`${newProduct.name} added successfully.`);
  }

  function logoutCustomer() {
    setCustomerSession((current) => ({ ...current, loggedIn: false }));
    dispatch({ type: "navigate", payload: "dashboard" });
    setToast("Customer logged out.");
  }

  function logoutAdmin() {
    setAdminSession((current) => ({ ...current, loggedIn: false }));
    if (state.route === "admin") {
      dispatch({ type: "navigate", payload: "dashboard" });
    }
    setToast("Admin logged out.");
  }

  function renderRoute() {
    if (!customerSession.loggedIn && state.route !== "admin" && state.route !== "dashboard") {
      return (
        <AuthGateway
          customerAuthMode={customerAuthMode}
          setCustomerAuthMode={setCustomerAuthMode}
          adminAuthMode={adminAuthMode}
          setAdminAuthMode={setAdminAuthMode}
          customerForm={customerForm}
          setCustomerForm={setCustomerForm}
          adminForm={adminForm}
          setAdminForm={setAdminForm}
          onCustomerAuth={handleCustomerAuth}
          onAdminAuth={handleAdminAuth}
        />
      );
    }

    switch (state.route) {
      case "home":
        return (
          <HomePage
            featuredProducts={featuredProducts}
            selectedCategory={selectedCategory}
            setSelectedCategory={setSelectedCategory}
            onSelectProduct={openProduct}
            onAddToCart={addToCart}
            onOpenShop={() => navigate("shop")}
            customerName={customerSession.name}
          />
        );
      case "shop":
        return (
          <ShopPage
            products={filteredProducts}
            selectedCategory={selectedCategory}
            setSelectedCategory={setSelectedCategory}
            onSelectProduct={openProduct}
            onAddToCart={addToCart}
          />
        );
      case "product":
        return (
          <ProductPage
            product={selectedProduct}
            onBack={() => navigate("shop")}
            onAddToCart={() => addToCart(selectedProduct)}
            onToggleWishlist={() => dispatch({ type: "toggle-wishlist", payload: selectedProduct.id })}
            inWishlist={state.wishlist.includes(selectedProduct.id)}
            onQuickView={() => setQuickViewId(selectedProduct.id)}
          />
        );
      case "cart":
        return <CartPage items={cartProducts} subtotal={subtotal} shipping={shipping} total={total} onNavigate={navigate} onCheckout={handleCheckout} />;
      case "wishlist":
        return <WishlistPage items={wishlistProducts} onSelectProduct={openProduct} onAddToCart={addToCart} />;
      case "dashboard":
        return (
          <CustomerDashboard
            loggedIn={customerSession.loggedIn}
            customerAuthMode={customerAuthMode}
            setCustomerAuthMode={setCustomerAuthMode}
            form={customerForm}
            setForm={setCustomerForm}
            onSubmit={handleCustomerAuth}
            orders={customerOrders}
            onOpenStore={() => navigate("home")}
            onLogout={logoutCustomer}
          />
        );
      case "admin":
        return (
          <AdminPanel
            loggedIn={adminSession.loggedIn}
            adminAuthMode={adminAuthMode}
            setAdminAuthMode={setAdminAuthMode}
            form={adminForm}
            setForm={setAdminForm}
            onSubmit={handleAdminAuth}
            orders={orders}
            onUpdateStatus={updateOrderStatus}
            onPrint={printOrder}
            addProductForm={addProductForm}
            setAddProductForm={setAddProductForm}
            onAddProduct={handleAddProduct}
            onLocalImageSelect={onLocalImageSelect}
            catalog={catalog}
            onLogout={logoutAdmin}
          />
        );
      case "tracking":
        return <TrackingPage orders={customerOrders} />;
      default:
        return null;
    }
  }

  return (
    <div className="app-shell enhanced-bg">
      <LoadingScreen loading={loading} />
      <LiveToast message={toast} />
      <Header
        mobileOpen={mobileOpen}
        setMobileOpen={setMobileOpen}
        onThemeToggle={() => dispatch({ type: "set-theme", payload: state.theme === "dark" ? "light" : "dark" })}
        onNavigate={navigate}
        onSearch={(value) => {
          dispatch({ type: "set-search", payload: value });
          if (customerSession.loggedIn && state.route !== "shop") {
            navigate("shop");
          }
        }}
        searchValue={state.search}
        customerLoggedIn={customerSession.loggedIn}
        adminLoggedIn={adminSession.loggedIn}
        onCustomerLogout={logoutCustomer}
        onAdminLogout={logoutAdmin}
      />
      <main className="mx-auto max-w-7xl px-4 pb-24 pt-6 sm:px-6 lg:px-8">
        <AnimatePresence mode="wait">
          <motion.div key={`${state.route}-${customerSession.loggedIn ? "customer" : "guest"}-${adminSession.loggedIn ? "admin" : "noadmin"}`} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -12 }} transition={{ duration: 0.28 }}>
            {renderRoute()}
          </motion.div>
        </AnimatePresence>
      </main>
      <QuickViewModal product={catalog.find((product) => product.id === quickViewId) ?? null} onClose={() => setQuickViewId(null)} onAddToCart={addToCart} />
    </div>
  );
}

function Header({
  mobileOpen,
  setMobileOpen,
  onThemeToggle,
  onNavigate,
  onSearch,
  searchValue,
  customerLoggedIn,
  adminLoggedIn,
  onCustomerLogout,
  onAdminLogout,
}: {
  mobileOpen: boolean;
  setMobileOpen: (value: boolean) => void;
  onThemeToggle: () => void;
  onNavigate: (route: AppRoute) => void;
  onSearch: (value: string) => void;
  searchValue: string;
  customerLoggedIn: boolean;
  adminLoggedIn: boolean;
  onCustomerLogout: () => void;
  onAdminLogout: () => void;
}) {
  const { state } = useStore();
  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-[color:var(--surface)]/88 backdrop-blur-2xl">
      <div className="mx-auto flex max-w-7xl items-center gap-4 px-4 py-4 sm:px-6 lg:px-8">
        <button className="flex items-center gap-3" onClick={() => onNavigate(customerLoggedIn ? "home" : "dashboard")}>
          <div className="logo-mark">e</div>
          <div>
            <div className="text-sm font-semibold tracking-[0.32em] text-white/85">E COMMERCE</div>
            <div className="text-xs text-[var(--muted)]">premium modern store</div>
          </div>
        </button>
        <FieldShell className="hidden flex-1 lg:flex">
          <Search size={16} className="text-white/50" />
          <input value={searchValue} onChange={(event) => onSearch(event.target.value)} placeholder="Search products, categories, brands..." />
        </FieldShell>
        <nav className="hidden items-center gap-5 lg:flex">
          {customerLoggedIn
            ? (["home", "shop", "wishlist", "cart", "tracking"] as AppRoute[]).map((route) => (
                <button key={route} className={`nav-link ${state.route === route ? "nav-link-active" : ""}`} onClick={() => onNavigate(route)}>
                  {routeLabels[route]}
                </button>
              ))
            : null}
          <button className="nav-link" onClick={() => onNavigate("dashboard")}>{customerLoggedIn ? "Account" : "Login / Signup"}</button>
          <button className="nav-link" onClick={() => onNavigate("admin")}>{adminLoggedIn ? "Admin Panel" : "Admin Login"}</button>
          {customerLoggedIn ? <button className="nav-link" onClick={onCustomerLogout}>Logout</button> : null}
          {adminLoggedIn ? <button className="nav-link" onClick={onAdminLogout}>Admin Logout</button> : null}
        </nav>
        <div className="hidden items-center gap-3 lg:flex">
          <button className="icon-btn" onClick={onThemeToggle}>
            {state.theme === "dark" ? <SunMedium size={18} /> : <MoonStar size={18} />}
          </button>
          {customerLoggedIn ? (
            <>
              <button className="icon-btn" onClick={() => onNavigate("wishlist")}><Heart size={18} /></button>
              <button className="icon-btn" onClick={() => onNavigate("cart")}><ShoppingBag size={18} /></button>
            </>
          ) : null}
        </div>
        <button className="icon-btn lg:hidden" onClick={() => setMobileOpen(!mobileOpen)}>
          {mobileOpen ? <X size={18} /> : <Menu size={18} />}
        </button>
      </div>
      <AnimatePresence>
        {mobileOpen ? (
          <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: "auto", opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="border-t border-white/10 px-4 py-4 lg:hidden">
            <div className="grid gap-3">
              <FieldShell>
                <Search size={16} className="text-white/50" />
                <input value={searchValue} onChange={(event) => onSearch(event.target.value)} placeholder="Search products..." />
              </FieldShell>
              <button className="mobile-link" onClick={() => onNavigate("dashboard")}>{customerLoggedIn ? "My Account" : "Login / Signup"}</button>
              <button className="mobile-link" onClick={() => onNavigate("admin")}>{adminLoggedIn ? "Admin Panel" : "Admin Login"}</button>
              {customerLoggedIn ? <button className="mobile-link" onClick={onCustomerLogout}>Logout</button> : null}
              {adminLoggedIn ? <button className="mobile-link" onClick={onAdminLogout}>Admin Logout</button> : null}
              {customerLoggedIn ? (
                <>
                  <button className="mobile-link" onClick={() => onNavigate("home")}>Store</button>
                  <button className="mobile-link" onClick={() => onNavigate("shop")}>Shop</button>
                  <button className="mobile-link" onClick={() => onNavigate("cart")}>Cart</button>
                </>
              ) : null}
            </div>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </header>
  );
}

function AuthGateway({
  customerAuthMode,
  setCustomerAuthMode,
  adminAuthMode,
  setAdminAuthMode,
  customerForm,
  setCustomerForm,
  adminForm,
  setAdminForm,
  onCustomerAuth,
  onAdminAuth,
}: {
  customerAuthMode: AuthMode;
  setCustomerAuthMode: (value: AuthMode) => void;
  adminAuthMode: AuthMode;
  setAdminAuthMode: (value: AuthMode) => void;
  customerForm: { name: string; email: string; password: string };
  setCustomerForm: React.Dispatch<React.SetStateAction<{ name: string; email: string; password: string }>>;
  adminForm: { email: string; password: string };
  setAdminForm: React.Dispatch<React.SetStateAction<{ email: string; password: string }>>;
  onCustomerAuth: (event: FormEvent) => void;
  onAdminAuth: (event: FormEvent) => void;
}) {
  return (
    <div className="grid gap-8">
      <section className="auth-hero">
        <div className="grid gap-8 lg:grid-cols-[1.05fr_0.95fr] lg:items-center">
          <div>
            <Badge>Auth first experience</Badge>
            <h1 className="mt-6 max-w-3xl text-5xl font-semibold leading-[1.02] text-white md:text-7xl">
              Login first, then shop in a cleaner, smoother, more premium store.
            </h1>
            <p className="mt-6 max-w-2xl text-base leading-8 text-white/65 md:text-lg">
              Customers sign in before shopping, checkout creates order history and delivery updates, and admins get a proper panel for products, statuses, and printable orders.
            </p>
            <div className="mt-10 grid gap-4 md:grid-cols-3">
              <MetricCard title="Customer Flow" value="Login" text="Browse, cart, checkout, track." />
              <MetricCard title="Admin Flow" value="Control" text="Orders, status, products, print." />
              <MetricCard title="Design" value="Modern" text="Cleaner background and smoother UI." />
            </div>
          </div>
          <GlassPanel className="hero-stack">
            <div className="hero-stack-card compact">
              <ShieldCheck size={20} className="text-amber-300" />
              <div>
                <div className="text-lg font-semibold">Customer Login / Signup</div>
                <div className="mt-2 text-sm text-[var(--muted)]">Required before add to cart and checkout.</div>
              </div>
            </div>
            <div className="hero-stack-card compact">
              <Package size={20} className="text-sky-300" />
              <div>
                <div className="text-lg font-semibold">Admin Panel</div>
                <div className="mt-2 text-sm text-[var(--muted)]">View all orders, update status, print, add products.</div>
              </div>
            </div>
          </GlassPanel>
        </div>
      </section>

      <div className="grid gap-6 lg:grid-cols-[1fr_1fr]">
        <AuthCard
          title="Customer Access"
          mode={customerAuthMode}
          setMode={setCustomerAuthMode}
          formFields={
            <>
              {customerAuthMode === "signup" ? (
                <FieldShell><User size={16} className="text-white/50" /><input value={customerForm.name} onChange={(event) => setCustomerForm((current) => ({ ...current, name: event.target.value }))} placeholder="Full name" /></FieldShell>
              ) : null}
              <FieldShell><User size={16} className="text-white/50" /><input value={customerForm.email} onChange={(event) => setCustomerForm((current) => ({ ...current, email: event.target.value }))} placeholder="Email address" /></FieldShell>
              <FieldShell><ShieldCheck size={16} className="text-white/50" /><input type="password" value={customerForm.password} onChange={(event) => setCustomerForm((current) => ({ ...current, password: event.target.value }))} placeholder="Password" /></FieldShell>
            </>
          }
          onSubmit={onCustomerAuth}
        />
        <AuthCard
          title="Admin Access"
          mode={adminAuthMode}
          setMode={setAdminAuthMode}
          formFields={
            <>
              <FieldShell><ShieldCheck size={16} className="text-white/50" /><input value={adminForm.email} onChange={(event) => setAdminForm((current) => ({ ...current, email: event.target.value }))} placeholder="Admin email" /></FieldShell>
              <FieldShell><ShieldCheck size={16} className="text-white/50" /><input type="password" value={adminForm.password} onChange={(event) => setAdminForm((current) => ({ ...current, password: event.target.value }))} placeholder="Admin password" /></FieldShell>
            </>
          }
          onSubmit={onAdminAuth}
        />
      </div>
    </div>
  );
}

function AuthCard({
  title,
  mode,
  setMode,
  formFields,
  onSubmit,
}: {
  title: string;
  mode: AuthMode;
  setMode: (value: AuthMode) => void;
  formFields: React.ReactNode;
  onSubmit: (event: FormEvent) => void;
}) {
  return (
    <GlassPanel>
      <div className="flex items-center justify-between gap-3">
        <SectionTitle eyebrow={title} title={mode === "login" ? "Login" : "Signup"} body="Simple access with a premium, easy-to-understand form." />
        <div className="flex gap-2">
          <button className={`chip-btn ${mode === "login" ? "chip-btn-active" : ""}`} onClick={() => setMode("login")}>Login</button>
          <button className={`chip-btn ${mode === "signup" ? "chip-btn-active" : ""}`} onClick={() => setMode("signup")}>Signup</button>
        </div>
      </div>
      <form className="mt-6 grid gap-4" onSubmit={onSubmit}>
        {formFields}
        <PrimaryButton type="submit">
          {mode === "login" ? <User size={16} /> : <UserRoundPlus size={16} />}
          {mode === "login" ? "Continue" : "Create account"}
        </PrimaryButton>
      </form>
    </GlassPanel>
  );
}

function HomePage({
  featuredProducts,
  selectedCategory,
  setSelectedCategory,
  onSelectProduct,
  onAddToCart,
  onOpenShop,
  customerName,
}: {
  featuredProducts: Product[];
  selectedCategory: string;
  setSelectedCategory: (value: string) => void;
  onSelectProduct: (productId: string) => void;
  onAddToCart: (product: Product) => void;
  onOpenShop: () => void;
  customerName: string;
}) {
  return (
    <div className="grid gap-10">
      <section className="clean-hero premium-glow">
        <div className="grid gap-8 lg:grid-cols-[1.08fr_0.92fr] lg:items-center">
          <div>
            <Badge>Welcome back, {customerName}</Badge>
            <h1 className="mt-6 max-w-3xl text-5xl font-semibold leading-[1.02] text-white md:text-7xl">
              Beautiful shopping, easier access, and a premium background that feels alive.
            </h1>
            <p className="mt-6 max-w-2xl text-base leading-8 text-white/65 md:text-lg">
              The store now opens after login, stays focused on products, and feels smoother with cleaner sections, stronger hierarchy, and a more atmospheric background.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <PrimaryButton onClick={onOpenShop}>Browse store <ArrowRight size={16} /></PrimaryButton>
              <SecondaryButton onClick={() => setSelectedCategory("Audio")}>Explore audio</SecondaryButton>
            </div>
          </div>
          <GlassPanel className="hero-stack">
            {featuredProducts.map((product) => (
              <button key={product.id} className="hero-stack-card" onClick={() => onSelectProduct(product.id)}>
                <img src={product.images[0]} alt={product.name} className="hero-stack-image" loading="lazy" />
                <div>
                  <div className="text-xs uppercase tracking-[0.2em] text-white/45">{product.category}</div>
                  <div className="mt-2 text-lg font-semibold">{product.name}</div>
                  <div className="mt-2 text-sm text-[var(--muted)]">{product.shortDescription}</div>
                </div>
              </button>
            ))}
          </GlassPanel>
        </div>
      </section>

      <section>
        <SectionTitle eyebrow="Categories" title="Easy sections, quick decisions" body="Customers can move through the store faster when categories are obvious and clean." />
        <div className="mt-6 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {["All", ...categories.map((category) => category.name)].map((category) => (
            <button key={category} className={`category-card ${selectedCategory === category ? "category-card-active" : ""}`} onClick={() => { setSelectedCategory(category); onOpenShop(); }}>
              <div className="text-lg font-semibold">{category}</div>
              <div className="mt-2 text-sm text-[var(--muted)]">
                {category === "All" ? "View the full curated collection." : categories.find((item) => item.name === category)?.description}
              </div>
            </button>
          ))}
        </div>
      </section>

      <section>
        <SectionTitle eyebrow="Featured" title="Products that feel premium at first glance" body="A stronger visual direction helps clients immediately understand the product quality and usability of the store." />
        <div className="mt-6 grid gap-6 md:grid-cols-2 xl:grid-cols-4">
          {featuredProducts.map((product) => (
            <ProductCard key={product.id} product={product} onSelectProduct={onSelectProduct} onAddToCart={onAddToCart} />
          ))}
        </div>
      </section>
    </div>
  );
}

function ShopPage({
  products,
  selectedCategory,
  setSelectedCategory,
  onSelectProduct,
  onAddToCart,
}: {
  products: Product[];
  selectedCategory: string;
  setSelectedCategory: (value: string) => void;
  onSelectProduct: (productId: string) => void;
  onAddToCart: (product: Product) => void;
}) {
  return (
    <div className="grid gap-8">
      <SectionTitle eyebrow="Shop" title="Browse with less friction" body="Search, filter by category, and add products without a messy layout." />
      <GlassPanel>
        <div className="flex flex-wrap gap-2">
          {["All", ...categories.map((category) => category.name)].map((category) => (
            <button key={category} className={`chip-btn ${selectedCategory === category ? "chip-btn-active" : ""}`} onClick={() => setSelectedCategory(category)}>
              {category}
            </button>
          ))}
        </div>
      </GlassPanel>
      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-4">
        {products.map((product) => (
          <ProductCard key={product.id} product={product} onSelectProduct={onSelectProduct} onAddToCart={onAddToCart} />
        ))}
      </div>
      {!products.length ? <EmptyState title="No products found" body="Try another search or choose a different category." /> : null}
    </div>
  );
}

function ProductPage({
  product,
  onBack,
  onAddToCart,
  onToggleWishlist,
  inWishlist,
  onQuickView,
}: {
  product: Product;
  onBack: () => void;
  onAddToCart: () => void;
  onToggleWishlist: () => void;
  inWishlist: boolean;
  onQuickView: () => void;
}) {
  return (
    <div className="grid gap-6">
      <button className="back-button" onClick={onBack}>
        <ArrowLeft size={16} />
        Back to shop
      </button>
      <div className="grid gap-6 lg:grid-cols-[0.95fr_1.05fr]">
        <GlassPanel className="product-showcase">
          <div className={`product-showcase-media bg-gradient-to-br ${product.heroGradient}`}>
            <img src={product.images[0]} alt={product.name} className="product-showcase-image" loading="lazy" />
          </div>
        </GlassPanel>
        <GlassPanel>
          <Badge>{product.category}</Badge>
          <h1 className="mt-4 text-4xl font-semibold">{product.name}</h1>
          <div className="mt-4 flex flex-wrap gap-3 text-sm text-[var(--muted)]">
            <span>{product.brand}</span>
            <span>{product.subcategory}</span>
            <span>{product.inventory} in stock</span>
          </div>
          <p className="mt-6 text-sm leading-8 text-[var(--muted)]">{product.description}</p>
          <div className="mt-6 flex items-end gap-4">
            <div className="text-4xl font-semibold">₹{product.price.toLocaleString("en-IN")}</div>
            <div className="pb-1 text-sm text-white/35 line-through">₹{product.originalPrice.toLocaleString("en-IN")}</div>
          </div>
          <div className="mt-5 flex items-center gap-2 text-sm text-white/70">
            <Star size={16} className="text-amber-300" />
            {product.rating} ({product.reviewCount} reviews)
          </div>
          <div className="mt-8 flex flex-wrap gap-3">
            <PrimaryButton onClick={onAddToCart}>Add to cart</PrimaryButton>
            <SecondaryButton onClick={onToggleWishlist}>{inWishlist ? "Wishlisted" : "Add to wishlist"}</SecondaryButton>
            <SecondaryButton onClick={onQuickView}>Quick view</SecondaryButton>
          </div>
        </GlassPanel>
      </div>
    </div>
  );
}

function CartPage({
  items,
  subtotal,
  shipping,
  total,
  onNavigate,
  onCheckout,
}: {
  items: Array<{ product: Product; productId: string; quantity: number }>;
  subtotal: number;
  shipping: number;
  total: number;
  onNavigate: (route: AppRoute) => void;
  onCheckout: () => void;
}) {
  const { dispatch } = useStore();
  if (!items.length) {
    return <EmptyState title="Your cart is empty" body="Add products to continue toward checkout." action={<PrimaryButton onClick={() => onNavigate("shop")}>Browse products</PrimaryButton>} />;
  }
  return (
    <div className="grid gap-6 lg:grid-cols-[1.05fr_0.95fr]">
      <GlassPanel>
        <SectionTitle eyebrow="Cart" title="Ready to order" body="Your selected products are listed clearly so checkout feels simple and fast." />
        <div className="mt-6 grid gap-4">
          {items.map((item) => (
            <div key={item.productId} className="cart-row">
              <img src={item.product.images[0]} alt={item.product.name} className="cart-image" loading="lazy" />
              <div className="flex-1">
                <div className="text-lg font-semibold">{item.product.name}</div>
                <div className="mt-2 text-sm text-[var(--muted)]">{item.product.shortDescription}</div>
                <div className="mt-4 flex items-center gap-2">
                  <button className="chip-btn" onClick={() => dispatch({ type: "update-cart", payload: { productId: item.productId, quantity: item.quantity - 1 } })}>
                    <Minus size={14} />
                  </button>
                  <span className="chip-btn">{item.quantity}</span>
                  <button className="chip-btn" onClick={() => dispatch({ type: "update-cart", payload: { productId: item.productId, quantity: item.quantity + 1 } })}>
                    <Plus size={14} />
                  </button>
                </div>
              </div>
              <div className="text-right">
                <div className="text-xl font-semibold">₹{(item.product.price * item.quantity).toLocaleString("en-IN")}</div>
                <button className="mt-4 text-sm text-rose-300" onClick={() => dispatch({ type: "remove-from-cart", payload: item.productId })}>
                  Remove
                </button>
              </div>
            </div>
          ))}
        </div>
      </GlassPanel>
      <GlassPanel>
        <SectionTitle eyebrow="Summary" title="Checkout overview" body="A clean summary block keeps the buying flow easy to understand." />
        <div className="mt-6 grid gap-4">
          <SummaryLine label="Subtotal" value={`₹${subtotal.toLocaleString("en-IN")}`} />
          <SummaryLine label="Shipping" value={shipping === 0 ? "Free" : `₹${shipping.toLocaleString("en-IN")}`} />
          <SummaryLine label="Total" value={`₹${total.toLocaleString("en-IN")}`} strong />
        </div>
        <div className="mt-8 grid gap-3">
          <PrimaryButton onClick={onCheckout}>Proceed to order</PrimaryButton>
          <SecondaryButton onClick={() => onNavigate("shop")}>Continue shopping</SecondaryButton>
        </div>
      </GlassPanel>
    </div>
  );
}

function WishlistPage({
  items,
  onSelectProduct,
  onAddToCart,
}: {
  items: Product[];
  onSelectProduct: (productId: string) => void;
  onAddToCart: (product: Product) => void;
}) {
  if (!items.length) {
    return <EmptyState title="Wishlist is empty" body="Save products here to come back to them later." />;
  }
  return (
    <div className="grid gap-8">
      <SectionTitle eyebrow="Wishlist" title="Saved products in one place" body="A lighter wishlist keeps the shopping flow tidy and easy to continue." />
      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-4">
        {items.map((product) => (
          <ProductCard key={product.id} product={product} onSelectProduct={onSelectProduct} onAddToCart={onAddToCart} />
        ))}
      </div>
    </div>
  );
}

function CustomerDashboard({
  loggedIn,
  customerAuthMode,
  setCustomerAuthMode,
  form,
  setForm,
  onSubmit,
  orders,
  onOpenStore,
  onLogout,
}: {
  loggedIn: boolean;
  customerAuthMode: AuthMode;
  setCustomerAuthMode: (value: AuthMode) => void;
  form: { name: string; email: string; password: string };
  setForm: React.Dispatch<React.SetStateAction<{ name: string; email: string; password: string }>>;
  onSubmit: (event: FormEvent) => void;
  orders: AdminOrder[];
  onOpenStore: () => void;
  onLogout: () => void;
}) {
  if (!loggedIn) {
    return (
      <GlassPanel>
        <AuthCard
          title="Customer Access"
          mode={customerAuthMode}
          setMode={setCustomerAuthMode}
          formFields={
            <>
              {customerAuthMode === "signup" ? (
                <FieldShell><User size={16} className="text-white/50" /><input value={form.name} onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))} placeholder="Full name" /></FieldShell>
              ) : null}
              <FieldShell><User size={16} className="text-white/50" /><input value={form.email} onChange={(event) => setForm((current) => ({ ...current, email: event.target.value }))} placeholder="Email address" /></FieldShell>
              <FieldShell><ShieldCheck size={16} className="text-white/50" /><input type="password" value={form.password} onChange={(event) => setForm((current) => ({ ...current, password: event.target.value }))} placeholder="Password" /></FieldShell>
            </>
          }
          onSubmit={onSubmit}
        />
      </GlassPanel>
    );
  }

  return (
    <div className="grid gap-6">
      <GlassPanel>
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="text-3xl font-semibold">{form.name}</div>
            <div className="mt-2 text-sm text-[var(--muted)]">{form.email}</div>
          </div>
          <div className="flex gap-3">
            <SecondaryButton onClick={onOpenStore}>Open store</SecondaryButton>
            <SecondaryButton onClick={onLogout}><LogOut size={16} />Logout</SecondaryButton>
          </div>
        </div>
      </GlassPanel>
      <GlassPanel>
        <SectionTitle eyebrow="Order History" title="Your orders and delivery updates" body="Every placed order appears here with current status and delivery progress." />
        <div className="mt-6 grid gap-4">
          {orders.length ? orders.map((order) => (
            <div key={order.id} className="order-panel">
              <div className="flex flex-wrap items-center gap-3">
                <div className="text-lg font-semibold">{order.id}</div>
                <Badge muted>{order.status}</Badge>
                <div className="text-sm text-[var(--muted)]">{order.eta}</div>
                <div className="ml-auto text-lg font-semibold">₹{order.total.toLocaleString("en-IN")}</div>
              </div>
            </div>
          )) : <div className="text-sm text-[var(--muted)]">No orders yet.</div>}
        </div>
      </GlassPanel>
    </div>
  );
}

function AdminPanel({
  loggedIn,
  adminAuthMode,
  setAdminAuthMode,
  form,
  setForm,
  onSubmit,
  orders,
  onUpdateStatus,
  onPrint,
  addProductForm,
  setAddProductForm,
  onAddProduct,
  onLocalImageSelect,
  catalog,
  onLogout,
}: {
  loggedIn: boolean;
  adminAuthMode: AuthMode;
  setAdminAuthMode: (value: AuthMode) => void;
  form: { email: string; password: string };
  setForm: React.Dispatch<React.SetStateAction<{ email: string; password: string }>>;
  onSubmit: (event: FormEvent) => void;
  orders: AdminOrder[];
  onUpdateStatus: (orderId: string, status: AdminOrder["status"]) => void;
  onPrint: (order: AdminOrder) => void;
  addProductForm: { name: string; brand: string; seller: string; category: string; subcategory: string; price: string; inventory: string; imageUrl: string; imageFilePreview: string };
  setAddProductForm: React.Dispatch<React.SetStateAction<{ name: string; brand: string; seller: string; category: string; subcategory: string; price: string; inventory: string; imageUrl: string; imageFilePreview: string }>>;
  onAddProduct: (event: FormEvent) => void;
  onLocalImageSelect: (event: ChangeEvent<HTMLInputElement>) => void;
  catalog: Product[];
  onLogout: () => void;
}) {
  if (!loggedIn) {
    return (
      <GlassPanel>
        <AuthCard
          title="Admin Access"
          mode={adminAuthMode}
          setMode={setAdminAuthMode}
          formFields={
            <>
              <FieldShell><ShieldCheck size={16} className="text-white/50" /><input value={form.email} onChange={(event) => setForm((current) => ({ ...current, email: event.target.value }))} placeholder="Admin email" /></FieldShell>
              <FieldShell><ShieldCheck size={16} className="text-white/50" /><input type="password" value={form.password} onChange={(event) => setForm((current) => ({ ...current, password: event.target.value }))} placeholder="Admin password" /></FieldShell>
            </>
          }
          onSubmit={onSubmit}
        />
      </GlassPanel>
    );
  }

  return (
    <div className="grid gap-6">
      <GlassPanel>
        <div className="flex flex-wrap items-center justify-between gap-4">
          <SectionTitle eyebrow="Admin Panel" title="Orders, statuses, receipts, and products" body="Manage the full order flow, update statuses, print orders, and add new products with image URL or local image." />
          <SecondaryButton onClick={onLogout}><LogOut size={16} />Logout</SecondaryButton>
        </div>
      </GlassPanel>

      <div className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
        <GlassPanel>
          <SectionTitle eyebrow="Order Management" title="All customer order data" body="See order details, update delivery status, and print receipts directly from the admin panel." />
          <div className="mt-6 grid gap-4">
            {orders.map((order) => (
              <div key={order.id} className="order-panel">
                <div className="flex flex-wrap items-center gap-3">
                  <div className="text-lg font-semibold">{order.id}</div>
                  <Badge muted>{order.status}</Badge>
                  <div className="text-sm text-[var(--muted)]">{order.customerName}</div>
                  <div className="ml-auto text-lg font-semibold">₹{order.total.toLocaleString("en-IN")}</div>
                </div>
                <div className="mt-3 text-sm text-[var(--muted)]">{order.customerEmail} | {order.addressLine}</div>
                <div className="mt-4 flex flex-wrap gap-2">
                  {(["Processing", "Packed", "Shipped", "Delivered"] as AdminOrder["status"][]).map((status) => (
                    <button key={status} className={`chip-btn ${order.status === status ? "chip-btn-active" : ""}`} onClick={() => onUpdateStatus(order.id, status)}>
                      {status}
                    </button>
                  ))}
                  <SecondaryButton onClick={() => onPrint(order)}><Printer size={16} />Print</SecondaryButton>
                </div>
              </div>
            ))}
          </div>
        </GlassPanel>

        <GlassPanel>
          <SectionTitle eyebrow="Add Product" title="Create a new listing" body="Add a product with category, price, and either an image URL or a local file preview." />
          <form className="mt-6 grid gap-4" onSubmit={onAddProduct}>
            <FieldShell><Package size={16} className="text-white/50" /><input value={addProductForm.name} onChange={(event) => setAddProductForm((current) => ({ ...current, name: event.target.value }))} placeholder="Product name" /></FieldShell>
            <FieldShell><Package size={16} className="text-white/50" /><input value={addProductForm.brand} onChange={(event) => setAddProductForm((current) => ({ ...current, brand: event.target.value }))} placeholder="Brand" /></FieldShell>
            <FieldShell><Package size={16} className="text-white/50" /><input value={addProductForm.seller} onChange={(event) => setAddProductForm((current) => ({ ...current, seller: event.target.value }))} placeholder="Seller" /></FieldShell>
            <div className="grid gap-3 md:grid-cols-2">
              <FieldShell><input value={addProductForm.category} onChange={(event) => setAddProductForm((current) => ({ ...current, category: event.target.value }))} placeholder="Category name" /></FieldShell>
              <FieldShell><input value={addProductForm.subcategory} onChange={(event) => setAddProductForm((current) => ({ ...current, subcategory: event.target.value }))} placeholder="Subcategory" /></FieldShell>
            </div>
            <div className="grid gap-3 md:grid-cols-2">
              <FieldShell><input value={addProductForm.price} onChange={(event) => setAddProductForm((current) => ({ ...current, price: event.target.value }))} placeholder="Price" /></FieldShell>
              <FieldShell><input value={addProductForm.inventory} onChange={(event) => setAddProductForm((current) => ({ ...current, inventory: event.target.value }))} placeholder="Inventory" /></FieldShell>
            </div>
            <FieldShell><input value={addProductForm.imageUrl} onChange={(event) => setAddProductForm((current) => ({ ...current, imageUrl: event.target.value }))} placeholder="Image URL" /></FieldShell>
            <label className="upload-field">
              <Upload size={16} />
              <span>Choose local image</span>
              <input type="file" accept="image/*" className="hidden" onChange={onLocalImageSelect} />
            </label>
            {addProductForm.imageFilePreview || addProductForm.imageUrl ? (
              <div className="upload-preview">
                <img src={addProductForm.imageFilePreview || addProductForm.imageUrl} alt="Preview" className="upload-preview-image" />
              </div>
            ) : null}
            <PrimaryButton type="submit">Add product</PrimaryButton>
          </form>
        </GlassPanel>
      </div>

      <GlassPanel>
        <SectionTitle eyebrow="Catalog" title="Current product listings" body="A quick product overview helps the admin confirm what is live in the store." />
        <div className="mt-6 grid gap-6 md:grid-cols-2 xl:grid-cols-4">
          {catalog.map((product) => (
            <div key={product.id} className="catalog-card">
              <img src={product.images[0]} alt={product.name} className="catalog-image" loading="lazy" />
              <div className="mt-3 text-lg font-semibold">{product.name}</div>
              <div className="mt-2 text-sm text-[var(--muted)]">{product.category}</div>
            </div>
          ))}
        </div>
      </GlassPanel>
    </div>
  );
}

function TrackingPage({ orders }: { orders: AdminOrder[] }) {
  if (!orders.length) {
    return <EmptyState title="No orders to track" body="Place an order first to see delivery updates here." />;
  }
  return (
    <div className="grid gap-6">
      <SectionTitle eyebrow="Tracking" title="Delivery updates for your orders" body="Track every order with live status progression from processing to delivered." />
      <div className="grid gap-4">
        {orders.map((order) => (
          <GlassPanel key={order.id}>
            <div className="flex flex-wrap items-center gap-3">
              <div className="text-lg font-semibold">{order.id}</div>
              <Badge muted>{order.status}</Badge>
              <div className="text-sm text-[var(--muted)]">{order.eta}</div>
              <div className="ml-auto inline-flex items-center gap-2 text-sm text-emerald-300">
                <CheckCircle2 size={16} />
                {order.status}
              </div>
            </div>
          </GlassPanel>
        ))}
      </div>
    </div>
  );
}

function ProductCard({
  product,
  onSelectProduct,
  onAddToCart,
}: {
  product: Product;
  onSelectProduct: (productId: string) => void;
  onAddToCart: (product: Product) => void;
}) {
  const { state, dispatch } = useStore();
  return (
    <HoverCard>
      <GlassPanel className="product-card-clean">
        <button className={`wishlist-fab ${state.wishlist.includes(product.id) ? "wishlist-fab-active" : ""}`} onClick={() => dispatch({ type: "toggle-wishlist", payload: product.id })}>
          <Heart size={16} fill={state.wishlist.includes(product.id) ? "currentColor" : "none"} />
        </button>
        <button className={`product-art-clean bg-gradient-to-br ${product.heroGradient}`} onClick={() => onSelectProduct(product.id)}>
          <img src={product.images[0]} alt={product.name} className="product-image-clean" loading="lazy" />
        </button>
        <div className="mt-4 text-xs uppercase tracking-[0.2em] text-white/45">{product.category}</div>
        <div className="mt-2 text-xl font-semibold">{product.name}</div>
        <div className="mt-2 text-sm text-[var(--muted)]">{product.shortDescription}</div>
        <div className="mt-4 flex items-center justify-between">
          <div className="text-2xl font-semibold">₹{product.price.toLocaleString("en-IN")}</div>
          <div className="inline-flex items-center gap-1 text-sm text-white/70">
            <Sparkles size={14} className="text-amber-300" />
            {product.rating}
          </div>
        </div>
        <div className="mt-5">
          <PrimaryButton className="w-full" onClick={() => onAddToCart(product)}>Add to cart</PrimaryButton>
        </div>
      </GlassPanel>
    </HoverCard>
  );
}

function MetricCard({ title, value, text }: { title: string; value: string; text: string }) {
  return (
    <div className="metric-clean">
      <div className="text-xs uppercase tracking-[0.22em] text-white/45">{title}</div>
      <div className="mt-3 text-3xl font-semibold text-white">{value}</div>
      <div className="mt-2 text-sm text-white/60">{text}</div>
    </div>
  );
}

function SummaryLine({ label, value, strong = false }: { label: string; value: string; strong?: boolean }) {
  return (
    <div className="flex items-center justify-between text-sm">
      <span className="text-[var(--muted)]">{label}</span>
      <span className={strong ? "text-xl font-semibold text-white" : "text-white/85"}>{value}</span>
    </div>
  );
}

function LiveToast({ message }: { message: string }) {
  return (
    <div className="live-toast">
      <Sparkles size={16} />
      <span>{message}</span>
    </div>
  );
}

function LoadingScreen({ loading }: { loading: boolean }) {
  return (
    <AnimatePresence>
      {loading ? (
        <motion.div initial={{ opacity: 1 }} exit={{ opacity: 0 }} className="loading-screen">
          <motion.div animate={{ rotate: 360 }} transition={{ repeat: Number.POSITIVE_INFINITY, ease: "linear", duration: 5 }} className="loading-ring" />
          <div className="mt-6 text-sm uppercase tracking-[0.45em] text-white/55">E COMMERCE</div>
        </motion.div>
      ) : null}
    </AnimatePresence>
  );
}

function QuickViewModal({
  product,
  onClose,
  onAddToCart,
}: {
  product: Product | null;
  onClose: () => void;
  onAddToCart: (product: Product) => void;
}) {
  return (
    <AnimatePresence>
      {product ? (
        <motion.div className="modal-overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
          <motion.div initial={{ y: 18, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 18, opacity: 0 }} className="modal-card">
            <button className="icon-btn absolute right-5 top-5" onClick={onClose}>
              <X size={16} />
            </button>
            <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
              <div className={`rounded-[28px] bg-gradient-to-br ${product.heroGradient} p-6`}>
                <img src={product.images[0]} alt={product.name} className="product-showcase-image" />
              </div>
              <div>
                <Badge>{product.category}</Badge>
                <h3 className="mt-4 text-3xl font-semibold">{product.name}</h3>
                <p className="mt-4 text-sm leading-7 text-[var(--muted)]">{product.description}</p>
                <div className="mt-6 flex gap-3">
                  <PrimaryButton onClick={() => onAddToCart(product)}>Add to cart</PrimaryButton>
                  <SecondaryButton onClick={onClose}>Close</SecondaryButton>
                </div>
              </div>
            </div>
          </motion.div>
        </motion.div>
      ) : null}
    </AnimatePresence>
  );
}
