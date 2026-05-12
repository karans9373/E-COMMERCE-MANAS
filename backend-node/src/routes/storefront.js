import { Router } from "express";
import { categories, dashboard, products } from "../data/seed.js";

const router = Router();

router.get("/storefront", (_req, res) => {
  res.json({
    categories,
    products,
    highlights: [
      "Trending products",
      "Flash sale countdown",
      "Seller onboarding",
      "Luxury CRM capture"
    ]
  });
});

router.get("/dashboard", (_req, res) => {
  res.json(dashboard);
});

router.get("/products", (req, res) => {
  const query = String(req.query.q || "").toLowerCase();
  const filtered = query
    ? products.filter((product) =>
        [product.name, product.brand, product.category, ...product.tags].some((value) =>
          value.toLowerCase().includes(query),
        ),
      )
    : products;
  res.json({ items: filtered });
});

export default router;
