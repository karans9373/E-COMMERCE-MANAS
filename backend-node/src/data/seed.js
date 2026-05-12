export const categories = [
  { id: "c1", name: "Signature Audio" },
  { id: "c2", name: "Precision Wearables" },
  { id: "c3", name: "Mobile Computing" },
  { id: "c4", name: "Smart Living" }
];

export const products = [
  { id: "p1", name: "Aurora X Noise-Cancelling Headphones", brand: "Velora", price: 28999, inventory: 18, category: "Signature Audio", tags: ["ANC", "Travel"] },
  { id: "p2", name: "Nova Pro Smartwatch", brand: "Atelier One", price: 21999, inventory: 25, category: "Precision Wearables", tags: ["Health", "Titanium"] },
  { id: "p3", name: "Atlas Air 14 Creator Laptop", brand: "Northframe", price: 104999, inventory: 12, category: "Mobile Computing", tags: ["Laptop", "Creator"] }
];

export const dashboard = {
  sales: [
    { month: "Jan", revenue: 640000, orders: 122 },
    { month: "Feb", revenue: 740000, orders: 131 },
    { month: "Mar", revenue: 910000, orders: 166 },
    { month: "Apr", revenue: 1190000, orders: 218 },
    { month: "May", revenue: 1360000, orders: 244 }
  ],
  traffic: [
    { channel: "Organic", value: 38 },
    { channel: "Instagram", value: 23 },
    { channel: "Referrals", value: 17 },
    { channel: "Marketplace", value: 12 },
    { channel: "Email", value: 10 }
  ],
  sellerMetrics: [
    { label: "GMV", value: "₹24.8L", change: "+18.2%" },
    { label: "Fulfilment Rate", value: "98.4%", change: "+2.1%" },
    { label: "Approval SLA", value: "2.8h", change: "-0.6h" },
    { label: "Commission Paid", value: "₹3.4L", change: "+11.4%" }
  ]
};
