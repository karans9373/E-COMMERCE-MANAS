import { Router } from "express";
import { issueToken } from "../middleware/auth.js";

const router = Router();

router.post("/login", (req, res) => {
  const user = {
    id: "user-demo",
    role: "customer",
    name: "Mamta Arora",
    email: req.body.email || "mamta@velora.store"
  };
  res.json({
    user,
    token: issueToken(user)
  });
});

router.post("/google", (_req, res) => {
  const user = {
    id: "google-demo",
    role: "customer",
    name: "Mamta Arora",
    email: "mamta@velora.store"
  };
  res.json({
    user,
    token: issueToken(user)
  });
});

router.post("/request-otp", (req, res) => {
  res.json({
    message: `OTP sent to ${req.body.email}`,
    otp: "2026"
  });
});

export default router;
