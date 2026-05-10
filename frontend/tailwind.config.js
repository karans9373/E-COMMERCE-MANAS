/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        terminal: {
          bg: "#050816",
          panel: "#0d152b",
          card: "#121d38",
          accent: "#2dd4bf",
          accent2: "#38bdf8",
          danger: "#fb7185",
          warning: "#f59e0b"
        }
      },
      boxShadow: {
        glass: "0 16px 50px rgba(15, 23, 42, 0.45)"
      },
      backgroundImage: {
        "grid-overlay":
          "linear-gradient(rgba(56,189,248,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(45,212,191,0.08) 1px, transparent 1px)"
      }
    }
  },
  plugins: []
}
