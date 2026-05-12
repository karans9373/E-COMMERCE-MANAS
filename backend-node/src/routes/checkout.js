import { Router } from "express";

const router = Router();

router.post("/checkout", (req, res) => {
  res.json({
    orderId: `OR-${Math.floor(20000 + Math.random() * 9000)}`,
    paymentStatus: req.body.paymentMethod === "COD" ? "pending" : "success",
    redirectRoute: "tracking"
  });
});

router.post("/payments/razorpay", (_req, res) => {
  res.json({
    provider: "razorpay",
    key: process.env.RAZORPAY_KEY_ID,
    status: "ready"
  });
});

router.post("/payments/stripe", (_req, res) => {
  res.json({
    provider: "stripe",
    key: process.env.STRIPE_SECRET_KEY ? "configured" : "missing",
    status: "ready"
  });
});

export default router;
