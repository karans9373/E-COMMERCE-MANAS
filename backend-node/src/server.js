import cookieParser from "cookie-parser";
import cors from "cors";
import dotenv from "dotenv";
import express from "express";
import rateLimit from "express-rate-limit";
import helmet from "helmet";
import mongoose from "mongoose";
import morgan from "morgan";
import authRoutes from "./routes/auth.js";
import checkoutRoutes from "./routes/checkout.js";
import storefrontRoutes from "./routes/storefront.js";

dotenv.config();

const app = express();

app.use(helmet());
app.use(
  cors({
    origin: process.env.CLIENT_ORIGIN,
    credentials: true
  }),
);
app.use(express.json({ limit: "1mb" }));
app.use(cookieParser());
app.use(morgan("dev"));
app.use(
  rateLimit({
    windowMs: 15 * 60 * 1000,
    max: 120
  }),
);

app.get("/api/health", (_req, res) => {
  res.json({ ok: true, service: "velora-commerce-api" });
});

app.use("/api/auth", authRoutes);
app.use("/api", storefrontRoutes);
app.use("/api", checkoutRoutes);

const port = Number(process.env.PORT || 5000);
const uri = process.env.MONGODB_URI;

mongoose
  .connect(uri)
  .then(() => {
    app.listen(port, () => {
      console.log(`Velora API listening on port ${port}`);
    });
  })
  .catch((error) => {
    console.error("MongoDB connection failed:", error.message);
    app.listen(port, () => {
      console.log(`Velora API listening on port ${port} without database connection`);
    });
  });
