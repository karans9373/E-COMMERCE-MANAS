import mongoose from "mongoose";

const AddressSchema = new mongoose.Schema(
  {
    title: String,
    name: String,
    line1: String,
    city: String,
    state: String,
    postalCode: String,
    country: String,
    phone: String
  },
  { _id: false }
);

const UserSchema = new mongoose.Schema(
  {
    name: { type: String, required: true },
    email: { type: String, required: true, unique: true },
    passwordHash: String,
    role: { type: String, enum: ["customer", "admin", "seller"], default: "customer" },
    avatar: String,
    googleId: String,
    rewardPoints: { type: Number, default: 0 },
    referralCode: String,
    verified: { type: Boolean, default: false },
    addresses: [AddressSchema]
  },
  { timestamps: true }
);

export const User = mongoose.models.User || mongoose.model("User", UserSchema);
