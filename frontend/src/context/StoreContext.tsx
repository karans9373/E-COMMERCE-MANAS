import { createContext, ReactNode, useContext, useMemo, useReducer } from "react";
import { addresses, dashboardOrders, profile } from "../data/mock";
import { AppRoute, CartItem, CurrencyCode, LanguageCode, StoreState, ThemeMode } from "../types";

type Action =
  | { type: "set-theme"; payload: ThemeMode }
  | { type: "navigate"; payload: AppRoute }
  | { type: "select-product"; payload: string }
  | { type: "set-search"; payload: string }
  | { type: "toggle-wishlist"; payload: string }
  | { type: "add-to-cart"; payload: CartItem }
  | { type: "update-cart"; payload: { productId: string; quantity: number } }
  | { type: "remove-from-cart"; payload: string }
  | { type: "clear-cart" }
  | { type: "save-for-later"; payload: string }
  | { type: "set-currency"; payload: CurrencyCode }
  | { type: "set-language"; payload: LanguageCode }
  | { type: "set-coupon"; payload: string }
  | { type: "view-product"; payload: string };

const initialState: StoreState = {
  theme: "dark",
  route: "home",
  selectedProductId: "p1",
  cart: [{ productId: "p1", quantity: 1, selectedColor: "Champagne", selectedSize: "Standard", selectedStorage: "N/A" }],
  wishlist: ["p3", "p7"],
  recentlyViewed: ["p1", "p2", "p3"],
  user: profile,
  addresses,
  orders: dashboardOrders,
  currency: "INR",
  language: "EN",
  couponCode: "LUXE10",
  search: "",
};

function reducer(state: StoreState, action: Action): StoreState {
  switch (action.type) {
    case "set-theme":
      return { ...state, theme: action.payload };
    case "navigate":
      return { ...state, route: action.payload };
    case "select-product":
      return { ...state, selectedProductId: action.payload, route: "product" };
    case "set-search":
      return { ...state, search: action.payload };
    case "toggle-wishlist":
      return {
        ...state,
        wishlist: state.wishlist.includes(action.payload)
          ? state.wishlist.filter((item) => item !== action.payload)
          : [...state.wishlist, action.payload],
      };
    case "add-to-cart": {
      const existing = state.cart.find((item) => item.productId === action.payload.productId);
      if (existing) {
        return {
          ...state,
          cart: state.cart.map((item) =>
            item.productId === action.payload.productId ? { ...item, quantity: item.quantity + action.payload.quantity } : item,
          ),
        };
      }
      return { ...state, cart: [...state.cart, action.payload] };
    }
    case "update-cart":
      return {
        ...state,
        cart: state.cart.map((item) =>
          item.productId === action.payload.productId ? { ...item, quantity: Math.max(1, action.payload.quantity) } : item,
        ),
      };
    case "remove-from-cart":
      return { ...state, cart: state.cart.filter((item) => item.productId !== action.payload) };
    case "clear-cart":
      return { ...state, cart: [] };
    case "save-for-later":
      return {
        ...state,
        cart: state.cart.map((item) => (item.productId === action.payload ? { ...item, savedForLater: !item.savedForLater } : item)),
      };
    case "set-currency":
      return { ...state, currency: action.payload };
    case "set-language":
      return { ...state, language: action.payload };
    case "set-coupon":
      return { ...state, couponCode: action.payload.trim().toUpperCase() };
    case "view-product":
      return {
        ...state,
        recentlyViewed: [action.payload, ...state.recentlyViewed.filter((item) => item !== action.payload)].slice(0, 6),
      };
    default:
      return state;
  }
}

const StoreContext = createContext<{ state: StoreState; dispatch: React.Dispatch<Action> } | null>(null);

export function StoreProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(reducer, initialState);
  const value = useMemo(() => ({ state, dispatch }), [state]);
  return <StoreContext.Provider value={value}>{children}</StoreContext.Provider>;
}

export function useStore() {
  const value = useContext(StoreContext);
  if (!value) {
    throw new Error("Store context is not available.");
  }
  return value;
}
